"""La méthode en cinq étapes, du besoin à la décision."""

import config as c
from svg import window

ICON_NAMES = ("people", "data", "sigma", "bars", "check")


def draw(m, lang, narrow):
    t = c.T[lang]
    steps = t["steps"]
    desc = " → ".join(f"{name} ({detail})" for name, detail in steps)
    height = 44 + (16 + 5 * 66 + 4 * 22 + 16 if narrow else 172)
    cv, pad, top = window(narrow, height, "./method.sh", t["methodology"], desc)
    for i, ((name, detail), icon) in enumerate(zip(steps, ICON_NAMES)):
        last = i == len(steps) - 1
        if narrow:
            x, y, w, h = pad, top + 16 + i * 88, cv.w - 2 * pad, 66
        else:
            w, h = (cv.w - 2 * pad - 4 * 22) / 5, 140
            x, y = pad + i * (w + 22), top + 16
        cv.rect(x, y, w, h, c.CARD, 10, c.GOLD if last else c.BORDER, f'class="rise" style="animation-delay:{i * .12:.2f}s"')
        color = c.GOLD if last else c.TEAL
        if narrow:
            cv.icon(icon, x + 16, y + 21, 24, color)
            cv.text(x + 56, y + 29, name, weight=700)
            cv.text(x + 56, y + 51, detail, fill=c.MUTED)
            if not last:
                cv.path(f"M{cv.w / 2} {y + h + 4}v13m-5-5l5 5 5-5", c.TEAL)
        else:
            cv.icon(icon, x + w / 2 - 14, y + 20, 28, color)
            cv.text(x + w / 2, y + 84, name, size=17, weight=700, anchor="middle", max_width=w - 10)
            cv.text(x + w / 2, y + 112, detail, fill=c.MUTED, anchor="middle", max_width=w - 8)
            if not last:
                cv.path(f"M{x + w + 4} {y + h / 2}h13m-5-5l5 5-5 5", c.TEAL)
    return cv
