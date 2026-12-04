"""Generate the terminal-style profile panels from public contribution data.

Writes two static SVGs used by the profile README:
  assets/terminal-contributions.svg   ->  `$ ./contributions.sh`  heatmap
  assets/terminal-whoami.svg          ->  `$ whoami`  ASCII avatar + stat cards

Standard library only. The ASCII avatar is read from assets/ascii-avatar.txt
(see make_ascii_avatar.py). Data comes from the public contributions fragment
of github.com, so no token is needed.

Usage: python scripts/terminal_stats.py [github-login]
"""
from __future__ import annotations

import re
import sys
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "moha-Youssef-Benchrif"
NAME = "Mohamed Youssef Benchrif"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Palette: navy panel, teal heat ramp, gold highlights (matches the banner).
BG = "#07121f"
BORDER = "#1b3350"
PANEL = "#0b1c30"
CARD = "#0d2036"
TEXT = "#d6e2f0"
MUTED = "#6f87a3"
GOLD = "#C9A45C"
TEAL = "#5EEAD4"
LEVELS = ["#10263d", "#1c4d57", "#2b8a86", "#45c2b2", "#5EEAD4"]
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
          "juil.", "août", "sept.", "oct.", "nov.", "déc."]
MONTH_SHORT = ["jan", "fév", "mar", "avr", "mai", "jun",
               "jul", "aoû", "sep", "oct", "nov", "déc"]
MONTH_LETTER = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]


def fmt_day(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]}"


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
def fetch_days() -> list[dict]:
    url = f"https://github.com/users/{LOGIN}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

    cells = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        cid = re.search(r'id="(contribution-day-component-(\d+)-(\d+))"', tag)
        day = re.search(r'data-date="([\d-]+)"', tag)
        lvl = re.search(r'data-level="(\d)"', tag)
        if cid and day and lvl:
            cells[cid.group(1)] = {
                "row": int(cid.group(2)),
                "col": int(cid.group(3)),
                "date": date.fromisoformat(day.group(1)),
                "level": int(lvl.group(1)),
                "count": 0,
            }
    for fid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"(\d+) contribution", text.strip())
        if fid in cells and m:
            cells[fid]["count"] = int(m.group(1))
    days = sorted(cells.values(), key=lambda c: c["date"])
    if not days:
        raise SystemExit("No contribution data found")
    return days


def compute_stats(days: list[dict]) -> dict:
    total = sum(d["count"] for d in days)
    active = [d for d in days if d["count"] > 0]

    # Longest streak.
    best_len, best_start, best_end = 0, None, None
    run_len, run_start = 0, None
    prev = None
    for d in days:
        if d["count"] > 0:
            if prev is not None and prev["count"] > 0:
                run_len += 1
            else:
                run_len, run_start = 1, d["date"]
            if run_len > best_len:
                best_len, best_start, best_end = run_len, run_start, d["date"]
        prev = d

    # Current streak (a zero-contribution "today" does not break it).
    idx = len(days) - 1
    if days[idx]["count"] == 0:
        idx -= 1
    cur_len, cur_end = 0, days[idx]["date"] if idx >= 0 else None
    while idx >= 0 and days[idx]["count"] > 0:
        cur_len += 1
        idx -= 1
    cur_start = cur_end - timedelta(days=cur_len - 1) if cur_len else None

    top = max(days, key=lambda d: d["count"])

    # Rolling last 12 calendar months.
    last = days[-1]["date"]
    keys = []
    y, m = last.year, last.month
    for _ in range(12):
        keys.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    keys.reverse()
    monthly = defaultdict(int)
    for d in days:
        monthly[(d["date"].year, d["date"].month)] += d["count"]

    return {
        "total": total,
        "active": len(active),
        "span": len(days),
        "best_streak": (best_len, best_start, best_end),
        "cur_streak": (cur_len, cur_start, cur_end),
        "top": (top["count"], top["date"]),
        "avg": total / len(active) if active else 0.0,
        "monthly": [(k, monthly[k]) for k in keys],
        "first": days[0]["date"],
        "last": last,
    }


# --------------------------------------------------------------------------
# SVG helpers
# --------------------------------------------------------------------------
def svg_open(w: int, h: int, title: str) -> list[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">',
        f"<title>{escape(title)}</title>",
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" '
        f'fill="{BG}" stroke="{BORDER}"/>',
    ]


def prompt_title(cx: int, y: int, command: str) -> str:
    return (
        f'<text x="{cx}" y="{y}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="17" font-weight="700">'
        f'<tspan fill="{TEAL}">{LOGIN}@github</tspan>'
        f'<tspan fill="{MUTED}"> ~ $ </tspan>'
        f'<tspan fill="{TEXT}">{escape(command)}</tspan></text>'
    )


def text(x, y, s, size=11, fill=TEXT, anchor="start", weight="400", extra="") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" '
        f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>'
        f"{escape(str(s))}</text>"
    )


# --------------------------------------------------------------------------
# Panel 1: contributions heatmap
# --------------------------------------------------------------------------
def build_heatmap(days: list[dict], stats: dict) -> str:
    W, H = 900, 262
    cell, gap = 13, 3
    pitch = cell + gap
    x0, y0 = 46, 92
    out = svg_open(W, H, f"Contributions de {LOGIN} sur les 12 derniers mois")
    out.append(prompt_title(W // 2, 38, "./contributions.sh"))

    # Month labels (skip a partial first month that would collide).
    labels, last_month = [], None
    first_by_col = {}
    for d in days:
        first_by_col.setdefault(d["col"], d["date"])
    for col in sorted(first_by_col):
        mo = first_by_col[col].month
        if mo != last_month:
            labels.append((col, mo))
            last_month = mo
    if len(labels) > 1 and labels[1][0] - labels[0][0] < 3:
        labels = labels[1:]
    for col, mo in labels:
        out.append(text(x0 + col * pitch, y0 - 10, MONTH_SHORT[mo - 1], 11, MUTED))

    for row, name in ((1, "lun"), (3, "mer"), (5, "ven")):
        out.append(text(x0 - 10, y0 + row * pitch + 11, name, 11, MUTED, "end"))

    for d in days:
        x, y = x0 + d["col"] * pitch, y0 + d["row"] * pitch
        n = d["count"]
        tip = f'{n} contribution{"s" if n != 1 else ""} · {fmt_day(d["date"])}'
        out.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" '
            f'fill="{LEVELS[d["level"]]}"><title>{escape(tip)}</title></rect>'
        )

    cap_y = y0 + 7 * pitch + 26
    out.append(text(x0, cap_y, f'{stats["total"]} contributions sur les 12 derniers mois',
                    13, TEXT, weight="700"))
    # Legend.
    lx = W - 40 - (5 * pitch) - 70
    out.append(text(lx, cap_y, "moins", 11, MUTED, "end"))
    for i, colour in enumerate(LEVELS):
        out.append(f'<rect x="{lx + 8 + i * pitch}" y="{cap_y - 11}" width="{cell}" '
                   f'height="{cell}" rx="3" fill="{colour}"/>')
    out.append(text(lx + 14 + 5 * pitch, cap_y, "plus", 11, MUTED))
    out.append("</svg>")
    return "\n".join(out)


# --------------------------------------------------------------------------
# Panel 2: whoami (ASCII avatar + stat cards + monthly bars)
# --------------------------------------------------------------------------
def card(x, y, w, h, label, value, unit, sub, accent=GOLD) -> list[str]:
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{CARD}" stroke="{BORDER}"/>',
        text(x + 14, y + 20, f"$ {label}", 11, MUTED),
        (
            f'<text x="{x + 14}" y="{y + 46}" font-family="{MONO}" font-size="26" '
            f'font-weight="700" fill="{accent}">{escape(str(value))}'
            f'<tspan font-size="12" font-weight="400" fill="{MUTED}">{escape(unit)}</tspan></text>'
        ),
        text(x + 14, y + 60, sub, 10, MUTED),
    ]
    return parts


def build_whoami(stats: dict) -> str:
    W, H = 900, 440
    out = svg_open(W, H, f"Profil de {NAME}")
    out.append(prompt_title(W // 2, 38, "whoami"))

    # ---- Left: terminal window with ASCII avatar --------------------------
    lx, ly, lw, lh = 24, 60, 420, 356
    out.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="10" '
               f'fill="{PANEL}" stroke="{BORDER}"/>')
    out.append(f'<path d="M{lx} {ly + 28}h{lw}" stroke="{BORDER}"/>')
    for i, colour in enumerate((GOLD, TEAL, MUTED)):
        out.append(f'<circle cx="{lx + 16 + i * 14}" cy="{ly + 14}" r="4" fill="{colour}" opacity=".85"/>')
    out.append(text(lx + lw // 2, ly + 18, f"{LOGIN}@github:~ ./identite.sh", 10, MUTED, "middle"))

    art_file = ASSETS / "ascii-avatar.txt"
    art = art_file.read_text(encoding="utf-8").splitlines() if art_file.exists() else []
    if art:
        cols = max(len(r) for r in art)
        char_w, line_h = 3.9, 6.5
        art_w = cols * char_w
        ax = lx + (lw - art_w) / 2
        ay = ly + 46
        for i, row in enumerate(art):
            if not row.strip():
                continue
            out.append(
                f'<text x="{ax:.1f}" y="{ay + i * line_h:.1f}" font-family="{MONO}" '
                f'font-size="6.5" fill="{TEAL}" fill-opacity=".9" xml:space="preserve" '
                f'textLength="{len(row) * char_w:.1f}" lengthAdjust="spacingAndGlyphs">'
                f"{escape(row)}</text>"
            )
    py = ly + lh - 30
    out.append(
        f'<text x="{lx + 16}" y="{py}" font-family="{MONO}" font-size="11">'
        f'<tspan fill="{TEAL}">{LOGIN}@github</tspan><tspan fill="{MUTED}">:~$ </tspan>'
        f'<tspan fill="{TEXT}">whoami</tspan></text>'
    )
    out.append(
        f'<text x="{lx + 16}" y="{py + 17}" font-family="{MONO}" font-size="12" '
        f'font-weight="700" fill="{GOLD}">{escape(NAME)} '
        f'<tspan fill="{TEAL}">▮<animate attributeName="opacity" values="1;0;1" '
        f'dur="1.1s" repeatCount="indefinite"/></tspan></text>'
    )

    # ---- Right: stat cards -----------------------------------------------
    rx = 456
    cw, ch, g = 204, 66, 12
    cur_n, cur_s, cur_e = stats["cur_streak"]
    big_n, big_s, big_e = stats["best_streak"]
    top_n, top_d = stats["top"]
    pct = round(stats["active"] / stats["span"] * 100)
    cards = [
        ("série actuelle", cur_n, " jours",
         f"{fmt_day(cur_s)} – {fmt_day(cur_e)}" if cur_n else "—"),
        ("plus longue série", big_n, " jours",
         f"{fmt_day(big_s)} – {fmt_day(big_e)}" if big_n else "—"),
        ("contributions", stats["total"], "", "sur les 12 derniers mois"),
        ("jours actifs", stats["active"], f" / {stats['span']}", f"{pct} % de la période"),
        ("meilleur jour", top_n, "", fmt_day(top_d)),
        ("moy. / jour actif", f"{stats['avg']:.1f}", "", "contributions"),
    ]
    for i, (label, val, unit, sub) in enumerate(cards):
        cx = rx + (i % 2) * (cw + g)
        cy = 60 + (i // 2) * (ch + g)
        out.extend(card(cx, cy, cw, ch, label, val, unit, sub))

    # ---- Right: monthly bars ---------------------------------------------
    by, bh = 60 + 3 * (ch + g), 356 - 3 * (ch + g)
    bw = 2 * cw + g
    out.append(f'<rect x="{rx}" y="{by}" width="{bw}" height="{bh}" rx="9" '
               f'fill="{CARD}" stroke="{BORDER}"/>')
    out.append(text(rx + 14, by + 20, "$ contributions / mois", 11, MUTED))
    monthly = stats["monthly"]
    peak = max((v for _, v in monthly), default=0) or 1
    area_w, base_y, max_h = bw - 28, by + bh - 26, bh - 66
    step = area_w / len(monthly)
    for i, ((yy, mm), v) in enumerate(monthly):
        h = max(2.0, v / peak * max_h) if v else 2.0
        x = rx + 14 + i * step + (step - 20) / 2
        is_last = i == len(monthly) - 1
        colour = GOLD if is_last else TEAL
        out.append(
            f'<rect x="{x:.1f}" y="{base_y - h:.1f}" width="20" height="{h:.1f}" rx="3" '
            f'fill="{colour}" fill-opacity="{1 if v == peak else .55}">'
            f"<title>{MONTHS[mm - 1]} {yy} · {v} contributions</title></rect>"
        )
        if v == peak:
            out.append(text(x + 10, base_y - h - 6, v, 10, TEXT, "middle", "700"))
        out.append(text(x + 10, base_y + 15, MONTH_LETTER[mm - 1], 10, MUTED, "middle"))
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    days = fetch_days()
    stats = compute_stats(days)
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "terminal-contributions.svg").write_text(build_heatmap(days, stats), encoding="utf-8")
    (ASSETS / "terminal-whoami.svg").write_text(build_whoami(stats), encoding="utf-8")
    cs, bs = stats["cur_streak"], stats["best_streak"]
    print(f'total={stats["total"]} active={stats["active"]}/{stats["span"]} '
          f'current={cs[0]} longest={bs[0]} top={stats["top"][0]} avg={stats["avg"]:.1f}')
    print("window:", stats["first"], "->", stats["last"])


if __name__ == "__main__":
    main()
