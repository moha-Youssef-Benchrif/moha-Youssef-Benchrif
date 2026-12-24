"""Rendu : XML valide, textes dans le cadre et sans chevauchement, échec sans écriture."""

import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import config  # noqa: E402
import main  # noqa: E402
import metrics  # noqa: E402
import svg  # noqa: E402
from generators import monthly  # noqa: E402

TODAY = date(2026, 12, 24)


def snapshot(daily, as_of=TODAY, big=1, languages=True):
    days = {(as_of - timedelta(i)).isoformat(): n for i, n in daily.items() if n}
    return {
        "as_of": as_of.isoformat(), "days": days,
        "window_totals": {"commits": sum(days.values()), "pull_requests": 0, "issues": 0,
                          "reviews": 0, "repositories": 0},
        "profile": {"stars": 4 * big, "followers": 21 * big, "public_repos": 13 * big,
                    "contributed_to": 0, "pull_requests": 3 * big, "issues": 0},
        "languages": {"Python": 2_600_000, "HTML": 800_000, "JavaScript": 560_000, "CSS": 100_000,
                      "Jupyter Notebook": 90_000, "Dockerfile": 1_300} if languages else {},
        "repos": {"Python": 6 * big, "HTML": 4, "JavaScript": 4, "CSS": 5,
                  "Jupyter Notebook": 1, "Dockerfile": 1} if languages else {},
    }


CASES = {
    "typical": snapshot({2: 3, 3: 1, 13: 4, 14: 2, 15: 9, 16: 1, 21: 30, 40: 7, 200: 17}),
    "empty": snapshot({}, languages=False),
    "huge": snapshot({i: 900 + i for i in range(358)}, big=10_000),
}
STATIC = ("link-linkedin", "link-email")


def overlaps(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 0.5 and min(a[3], b[3]) - max(a[1], b[1]) > 0.5


class Rendering(unittest.TestCase):
    def canvases(self):
        for case, data in CASES.items():
            m = metrics.summarize(data)
            for lang in config.LANGS:
                for narrow in (False, True):
                    for name, cv in main.canvases(m, lang, narrow).items():
                        yield f"{case}/{lang}/{'narrow' if narrow else 'wide'}/{name}", name, narrow, cv

    def test_every_panel_is_valid_self_contained_svg(self):
        for label, name, narrow, cv in self.canvases():
            with self.subTest(label):
                svg = cv.svg()
                root = ET.fromstring(svg)
                self.assertEqual(root.get("viewBox"), f"0 0 {cv.w:g} {cv.h:g}")
                if name not in STATIC:
                    self.assertEqual(cv.w, config.NARROW if narrow else config.WIDE)
                self.assertNotRegex(svg, r"<script|foreignObject|href=|url\(http|NaN|None")
                self.assertTrue(cv.title and cv.desc)
                self.assertLess(len(svg.encode()), 100_000)

    def test_text_stays_inside_the_frame_and_never_collides(self):
        for label, _, _, cv in self.canvases():
            with self.subTest(label):
                for box in cv.boxes:
                    self.assertGreaterEqual(box[0], 0, box)
                    self.assertLessEqual(box[2], cv.w, box)
                    self.assertGreaterEqual(box[1], 0, box)
                    self.assertLessEqual(box[3], cv.h, box)
                clashes = [(a[4], b[4]) for i, a in enumerate(cv.boxes) for b in cv.boxes[i + 1:] if overlaps(a, b)]
                self.assertEqual(clashes, [])

    def test_text_colours_are_readable_on_every_surface(self):
        def luminance(colour):
            channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        for ink in (config.TEXT, config.MUTED, config.TEAL, config.GOLD, config.POS, config.NEG):
            for surface in (config.BG, config.BG2, config.CARD):
                high, low = sorted((luminance(ink), luminance(surface)), reverse=True)
                self.assertGreaterEqual((high + 0.05) / (low + 0.05), 4.5, f"{ink} sur {surface}")

    def test_french_panels_carry_french_text(self):
        m = metrics.summarize(CASES["typical"])
        self.assertIn("30 derniers jours", main.canvases(m, "fr", False)["dashboard"].svg())
        self.assertIn("Last 30 days", main.canvases(m, "en", False)["dashboard"].svg())


class Calendar(unittest.TestCase):
    def test_every_month_is_labelled_in_both_languages_and_widths(self):
        m = metrics.summarize(CASES["typical"])
        for lang in config.LANGS:
            for narrow in (False, True):
                labels = [box[4] for box in main.canvases(m, lang, narrow)["contributions"].boxes]
                for month in config.MONTHS[lang]:
                    self.assertIn(month.rstrip("."), labels, f"{lang} étroit={narrow}")

    def test_narrow_heatmap_ends_just_below_its_last_line(self):
        m = metrics.summarize(CASES["typical"])
        for lang in config.LANGS:
            cv = main.canvases(m, lang, True)["contributions"]
            self.assertLessEqual(cv.h - max(box[3] for box in cv.boxes), 28, lang)

    def test_french_first_of_the_month_is_written_1er(self):
        self.assertEqual(svg.day(date(2025, 10, 1), "fr"), "1er oct. 2025")
        self.assertEqual(svg.day(date(2025, 10, 1), "en"), "1 Oct 2025")


class ReadmeImages(unittest.TestCase):
    def test_panels_keep_their_own_size_and_are_centered(self):
        for lang in config.LANGS:
            text = main.pages.page(lang)
            self.assertNotIn('width="100%"', text, lang)   # sinon la version étroite est agrandie sur tablette
            self.assertEqual(text.count("<picture>"), text.count('<p align="center">'), lang)


class Axis(unittest.TestCase):
    def test_ceiling_stays_close_to_the_peak_with_a_whole_midpoint(self):
        self.assertEqual([monthly.nice_ceiling(v) for v in (0, 5, 113, 201)], [4, 6, 120, 240])
        for value in range(1, 5000):
            top = monthly.nice_ceiling(value)
            self.assertTrue(value <= top <= max(4, value * 1.5) and top % 2 == 0, (value, top))


class Writing(unittest.TestCase):
    def run_in(self, root, data):
        return main.build(Path(root), data)

    def test_first_run_writes_every_asset(self):
        with tempfile.TemporaryDirectory() as root:
            written = self.run_in(root, CASES["typical"])
            self.assertIn("assets/banner.svg", written)
            self.assertIn("assets/fr/dashboard-narrow.svg", written)
            self.assertEqual(json.loads((Path(root) / "assets/data.json").read_text("utf-8"))["as_of"], "2026-12-24")

    def test_same_figures_next_day_write_nothing(self):
        with tempfile.TemporaryDirectory() as root:
            quiet = snapshot({100: 5})
            self.run_in(root, quiet)
            tomorrow = dict(quiet, as_of="2026-12-25")
            self.assertEqual(self.run_in(root, tomorrow), [])

    def test_new_contribution_rewrites_the_assets(self):
        with tempfile.TemporaryDirectory() as root:
            self.run_in(root, snapshot({100: 5}))
            self.assertTrue(self.run_in(root, snapshot({100: 5, 0: 1})))

    def test_a_failing_panel_keeps_the_previous_render(self):
        with tempfile.TemporaryDirectory() as root:
            self.run_in(root, snapshot({100: 5}))
            before = {p: p.read_bytes() for p in Path(root).rglob("*") if p.is_file()}
            with mock.patch.object(main.streak, "draw", side_effect=ValueError("boom")):
                with self.assertRaises(ValueError):
                    self.run_in(root, snapshot({100: 5, 0: 1}))
            self.assertEqual(before, {p: p.read_bytes() for p in Path(root).rglob("*") if p.is_file()})

    def test_readme_figures_change_without_touching_the_rest(self):
        text = "mon texte\n<!-- data:start -->\nancien\n<!-- data:end -->\nla suite\n"
        result = main.replace_block(text, "nouveau")
        self.assertEqual(result, "mon texte\n<!-- data:start -->\nnouveau\n<!-- data:end -->\nla suite\n")

    def test_readmes_reference_only_files_that_are_generated(self):
        with tempfile.TemporaryDirectory() as root:
            main.build(Path(root), CASES["typical"], readme=True)
            for name, lang in (("README.md", "en"), ("README.fr.md", "fr")):
                text = (Path(root) / name).read_text("utf-8")
                links = re.findall(r'(?:src|srcset)="([^"]+)"', text)
                self.assertGreater(len(links), 20)
                for link in links:
                    self.assertTrue((Path(root) / link).is_file(), f"{name} → {link}")
                self.assertNotIn("img.shields.io", text)


if __name__ == "__main__":
    unittest.main()
