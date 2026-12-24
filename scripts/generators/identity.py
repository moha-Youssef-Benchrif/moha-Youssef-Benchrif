"""whoami : portrait ASCII (issu de l'avatar) et fiche en terminal."""

from pathlib import Path
from xml.sax.saxutils import escape

import config as c
from svg import window, wrap

PORTRAIT = Path(__file__).resolve().parents[2] / "assets" / "ascii-avatar.txt"
CHAR, LINE = 3.9, 7.8   # pas d'un caractère et d'une ligne du portrait


def art():
    lines = PORTRAIT.read_text("utf-8").rstrip("\n").split("\n")
    return lines, max(len(line) for line in lines)


def _portrait(cv, x, y):
    lines, cols = art()
    width, height = cols * CHAR, len(lines) * LINE
    cv.defs.append(f'<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="{x}" y1="{y}" x2="{x + width}" '
                   f'y2="{y + height}"><stop offset="0" stop-color="{c.TEAL}"/>'
                   f'<stop offset="1" stop-color="{c.CYAN}"/></linearGradient>'
                   f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c.CYAN}" '
                   f'stop-opacity="0"/><stop offset=".5" stop-color="{c.CYAN}" stop-opacity=".28"/>'
                   f'<stop offset="1" stop-color="{c.CYAN}" stop-opacity="0"/></linearGradient>')
    spans = []
    for i, line in enumerate(lines):
        if line.strip():
            spans.append(f'<tspan x="{x:g}" y="{y + (i + 1) * LINE:g}" textLength="{len(line) * CHAR:.1f}" '
                         f'lengthAdjust="spacingAndGlyphs">{escape(line)}</tspan>')
    cv.add(f'<text font-family="{c.MONO}" font-size="{CHAR / .6:.2f}" fill="url(#ink)" xml:space="preserve" '
           f'aria-hidden="true">{"".join(spans)}</text>')
    # deux passages de balayage, puis plus rien
    cv.add(f'<rect class="motion scan" x="{x:g}" y="{y:g}" width="{width:g}" height="36" fill="url(#beam)" '
           f'opacity="0"/>')
    cv.css.append(f".scan{{animation:scan 2.8s ease-in-out .6s 2}}@keyframes scan{{0%{{opacity:1;transform:"
                  f"translateY(0)}}100%{{opacity:1;transform:translateY({height - 36:.0f}px)}}}}")
    cv.reserve(x, y, x + width, y + height, "portrait")
    return width, height


def sections(t):
    return (("whoami", [(c.NAME, c.GOLD)]),
            ("education", [(t["education"], c.TEXT)]),
            ("location", [(t["location"], c.TEXT)]),
            ("interests", [(f"• {item}", c.TEXT) for item in t["interests"]]),
            ("status", [(t["status"][0], c.TEXT), (t["status"][1], c.POS)]))


def _terminal(cv, t, x, y, width):
    for command, values in sections(t):
        cv.spans(x, y, [("$ ", c.TEAL), (command, c.MUTED)])
        y += 22
        for text, color in values:
            size = 19 if command == "whoami" else c.MIN_FONT
            for line in wrap(text, size, width - 16):
                cv.text(x + 16, y, line, size=size, fill=color, weight=700 if command == "whoami" else 400)
                y += size + 6
        y += 10
    cv.spans(x, y, [("$ ", c.TEAL), ("█", c.TEAL, "blink")])
    return y


def draw(m, lang, narrow):
    t = c.T[lang]
    desc = ". ".join(f"{name}: {', '.join(v for v, _ in values)}" for name, values in sections(t))
    lines, cols = art()
    portrait_h = len(lines) * LINE
    if narrow:   # la hauteur suit le texte, dont le nombre de lignes varie selon la langue
        probe, pad, top = window(narrow, 2000, "whoami", c.NAME, desc)
        height = int(_terminal(probe, t, pad, top + 14 + portrait_h + 34, probe.w - 2 * pad) + 22)
        cv, pad, top = window(narrow, height, "whoami", c.NAME, desc)
        _portrait(cv, (cv.w - cols * CHAR) / 2, top + 14)
        _terminal(cv, t, pad, top + 14 + portrait_h + 34, cv.w - 2 * pad)
    else:
        height = int(max(portrait_h + 44 + 32, 490))
        cv, pad, top = window(narrow, height, "whoami", c.NAME, desc)
        width, height_ = _portrait(cv, pad, top + (height - top - portrait_h) / 2)
        _terminal(cv, t, pad + width + 30, top + 32, cv.w - 2 * pad - width - 30)
    return cv
