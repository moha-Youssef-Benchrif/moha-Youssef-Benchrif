"""Briques SVG communes : texte mesuré, fenêtre terminal, icônes.

Les SVG sont chargés comme images par GitHub : pas de script, pas de police
externe. Les largeurs de texte sont estimées au cas le plus large, et un texte
qui ne tient pas fait échouer la génération au lieu de déborder.
"""

from xml.sax.saxutils import escape

import config as c

# tracés 24×24, dessinés au trait
ICONS = {
    "calendar": "M4 6h16v14H4zM4 10h16M8 3v5M16 3v5",
    "flame": "M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 3-6 1 2 2 2 3 2 0-3-1-4 0-7z",
    "bars": "M5 20V11M12 20V5M19 20v-6M3 20h18",
    "check": "M4 12l5 5L20 6",
    "plus": "M12 5v14M5 12h14",
    "trophy": "M8 4h8v5a4 4 0 0 1-8 0zM8 6H4c0 3 2 4 4 4M16 6h4c0 3-2 4-4 4M12 13v4M8 20h8",
    "gauge": "M4 18a8 8 0 1 1 16 0M12 18l4-6",
    "star": "M12 3l2.7 5.6 6.1.8-4.5 4.2 1.2 6L12 16.7 6.500 19.600l1.200-6L3.200 9.400l6.100-.8z",
    "commit": "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM2 12h6M16 12h6",
    "pr": "M6 8v8M6 4a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM6 16a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM18 16a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM18 16V9l-4-4M14 9V5h4",
    "issue": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 8v5M12 16v.5",
    "repo": "M6 3h13v15H6a2 2 0 0 0 0 4h13M6 3a2 2 0 0 0-2 2v15",
    "people": "M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21c0-4 3-7 7-7s7 3 7 7M17 4a4 4 0 0 1 0 7M18 14c3 1 4 3 4 7",
    "code": "M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16",
    "data": "M12 3c4.4 0 8 1.300 8 3s-3.600 3-8 3-8-1.300-8-3 3.600-3 8-3zM4 6v12c0 1.700 3.600 3 8 3s8-1.300 8-3V6M4 12c0 1.700 3.600 3 8 3s8-1.300 8-3",
    "sigma": "M18 5H6l7 7-7 7h12",
    "gear": "M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM12 2v4M12 18v4M2 12h4M18 12h4M5 5l3 3M16 16l3 3M19 5l-3 3M8 16l-3 3",
    "mail": "M3 6h18v12H3zM3 7l9 7 9-7",
    "link": "M5 4h14a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1zM8 10v7M8 7v.5M12 17v-7M12 13c0-4 5-4 5 0v4",
}

ANIMATIONS = (
    ".rise{animation:rise .6s ease-out backwards}"
    "@keyframes rise{from{opacity:0;transform:translateY(8px)}}"
    ".draw{stroke-dasharray:1;animation:draw 1.6s ease-out .3s backwards}"
    "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
    ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{fill-opacity:0}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}.motion{display:none}}"
)


class LayoutError(ValueError):
    pass


def width_of(text, size, font="mono"):
    return len(text) * size * (c.MONO_EM if font == "mono" else c.SANS_EM)


def wrap(text, size, width, font="mono"):
    """Découpe en lignes qui tiennent dans width."""
    lines = []
    for word in text.split():
        candidate = f"{lines[-1]} {word}" if lines else word
        if lines and width_of(candidate, size, font) <= width:
            lines[-1] = candidate
        else:
            if width_of(word, size, font) > width:
                raise LayoutError(f"mot trop large : {word}")
            lines.append(word)
    return lines


class Canvas:
    def __init__(self, width, height, title, desc):
        self.w, self.h = width, height
        self.title, self.desc = title, desc
        self.body, self.defs, self.css = [], [], []
        self.boxes = []   # (x0, y0, x1, y1, texte) : sert aux tests de chevauchement

    def add(self, markup):
        self.body.append(markup)

    def text(self, x, y, s, size=c.MIN_FONT, fill=c.TEXT, font="mono", weight=400,
             anchor="start", max_width=None, cls="", deco=False, extra=""):
        s = str(s)
        width = width_of(s, size, font)
        if max_width is not None and width > max_width:
            fitted = size * max_width / width
            if fitted < c.MIN_FONT:
                raise LayoutError(f"« {s} » ne tient pas dans {max_width:.0f} px à {c.MIN_FONT} px")
            size, width = int(fitted * 10) / 10, int(fitted * 10) / 10 * width / size
        left = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
        if not deco:
            if size < c.MIN_FONT:
                raise LayoutError(f"« {s} » : {size} px est sous le minimum")
            self.boxes.append((left, y - size * 0.76, left + width, y + size * 0.2, s))
        family = c.MONO if font == "mono" else c.SANS
        attrs = f' class="{cls}"' if cls else ""
        hidden = ' aria-hidden="true"' if deco else ""
        anchor_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
        weight_attr = f' font-weight="{weight}"' if weight != 400 else ""
        self.add(f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{size:g}" fill="{fill}"'
                 f'{weight_attr}{anchor_attr}{attrs}{hidden}{" " + extra if extra else ""}>{escape(s)}</text>')
        return width

    def spans(self, x, y, parts, size=c.MIN_FONT, weight=400):
        """Une ligne en plusieurs couleurs : parts = [(texte, couleur[, classe]), ...].

        Un curseur placé ainsi suit le texte, quelle que soit la police réellement utilisée.
        """
        line = "".join(part[0] for part in parts)
        width = width_of(line, size)
        if x + width > self.w:
            raise LayoutError(f"ligne trop large : {line}")
        self.boxes.append((x, y - size * 0.76, x + width, y + size * 0.2, line))
        inner = "".join(f'<tspan fill="{fill}"' + "".join(f' class="{k}"' for k in cls) + f'>{escape(text)}</tspan>'
                        for text, fill, *cls in parts)
        weight_attr = f' font-weight="{weight}"' if weight != 400 else ""
        self.add(f'<text x="{x:g}" y="{y:g}" font-family="{c.MONO}" font-size="{size:g}"{weight_attr} '
                 f'xml:space="preserve">{inner}</text>')
        return width

    def rect(self, x, y, w, h, fill="none", rx=0, stroke=None, extra=""):
        line = f' stroke="{stroke}"' if stroke else ""
        round_ = f' rx="{rx:g}"' if rx else ""
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{round_} fill="{fill}"{line}'
                 f'{" " + extra if extra else ""}/>')

    def path(self, d, stroke="none", fill="none", width=1.5, extra=""):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width:g}" '
                 f'stroke-linecap="round" stroke-linejoin="round"{" " + extra if extra else ""}/>')

    def reserve(self, x0, y0, x1, y1, name):
        """Zone occupée par un dessin : aucun texte ne doit la recouvrir."""
        self.boxes.append((x0, y0, x1, y1, name))

    def icon(self, name, x, y, size=18, color=c.TEAL):
        self.add(f'<g transform="translate({x:g} {y:g}) scale({size / 24:.3f})" aria-hidden="true">'
                 f'<path d="{ICONS[name]}" fill="none" stroke="{color}" stroke-width="1.8" '
                 f'stroke-linecap="round" stroke-linejoin="round"/></g>')

    def svg(self):
        style = f"<style>{ANIMATIONS}{''.join(self.css)}</style>" if self.css or any(
            'class="' in b for b in self.body) else ""
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w:g}" height="{self.h:g}" '
                f'viewBox="0 0 {self.w:g} {self.h:g}" role="img" aria-labelledby="t d">'
                f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>'
                f'{style}{defs}{"".join(self.body)}</svg>\n')


def window(narrow, height, command, title, desc, right=""):
    """Panneau « fenêtre terminal » commun. Renvoie (canvas, marge, haut du contenu)."""
    width = c.NARROW if narrow else c.WIDE
    pad = c.PAD_NARROW if narrow else c.PAD_WIDE
    cv = Canvas(width, height, title, desc)
    cv.rect(0.5, 0.5, width - 1, height - 1, c.BG, c.RADIUS, c.BORDER)
    cv.path(f"M1 44H{width - 1}", c.BORDER, width=1)
    for i, color in enumerate((c.GOLD, c.TEAL, c.MUTED)):
        cv.add(f'<circle cx="{pad + 5 + i * 14}" cy="22" r="4" fill="{color}"/>')
    x = pad + 52
    parts = [("~ $ ", c.MUTED), (command, c.TEXT)]
    if not narrow:
        parts = [(f"{c.LOGIN}@github", c.TEAL), (" ", c.MUTED)] + parts
    cv.spans(x, 27, parts, weight=700)
    if right and not narrow:
        cv.text(width - pad, 27, right, fill=c.MUTED, anchor="end")
    return cv, pad, 44


def number(value, lang, digits=0):
    text = f"{value:,.{digits}f}"
    return text.replace(",", " ").replace(".", ",") if lang == "fr" else text


def day(d, lang, year=True):
    number_ = "1er" if lang == "fr" and d.day == 1 else d.day
    text = f"{number_} {c.MONTHS[lang][d.month - 1]}"
    return f"{text} {d.year}" if year else text


def period(start, end, lang):
    if start is None:
        return ""
    if start == end:
        return day(end, lang)
    return f"{day(start, lang, start.year != end.year)} – {day(end, lang)}"
