"""Technologies par domaine : ce qui est visible dans le code, puis le reste."""

import config as c
from svg import width_of, window

ICON_NAMES = ("code", "data", "sigma", "gear")
CHIP_H, GAP = 30, 8


def _layout(items, width):
    """[(texte, x, y, largeur)] avec retour à la ligne ; renvoie aussi la hauteur."""
    placed, x, y = [], 0, 0
    for item in items:
        chip = width_of(item, c.MIN_FONT) + 24
        if x and x + chip > width:
            x, y = 0, y + CHIP_H + GAP
        placed.append((item, x, y, chip))
        x += chip + GAP
    return placed, y + CHIP_H


def draw(m, lang, narrow):
    t = c.T[lang]
    pad = c.PAD_NARROW if narrow else c.PAD_WIDE
    total_w = c.NARROW if narrow else c.WIDE
    label_w = 0 if narrow else 262
    width = total_w - 2 * pad - label_w
    groups = [(names[lang], items, ICON_NAMES[i], False) for i, (names, items) in enumerate(c.TECH)]
    groups.append((t["also"], c.TECH_ALSO, "plus", True))
    layouts = [_layout(items, width) for _, items, _, _ in groups]
    head = 30 if narrow else 0
    height = 44 + 20 + sum(h + head + 20 for _, h in layouts) + 8
    desc = ". ".join(f"{name}: {', '.join(items)}" for name, items, _, _ in groups)
    cv, pad, top = window(narrow, height, "cat stack.yml", t["stack"], desc)
    y = top + 20
    for (name, _, icon, extra), (placed, block) in zip(groups, layouts):
        if extra:
            cv.path(f"M{pad} {y - 10}H{total_w - pad}", c.BORDER, width=1)
        cv.icon(icon, pad, y + 6, color=c.MUTED if extra else c.TEAL)
        cv.text(pad + 28, y + 20, name, fill=c.MUTED, weight=700,
                max_width=(total_w - 2 * pad - 28) if narrow else label_w - 34)
        for item, x, row, chip in placed:
            left, up = pad + label_w + x, y + head + row
            cv.rect(left, up, chip, CHIP_H, "none" if extra else c.CARD, 8, c.BORDER,
                    'stroke-dasharray="4 3"' if extra else "")
            cv.text(left + chip / 2, up + 20, item, fill=c.MUTED if extra else c.TEXT, anchor="middle")
        y += head + block + 20
    return cv
