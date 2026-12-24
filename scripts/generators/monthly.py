"""Barres des 12 derniers mois : échelle linéaire, meilleur mois et moyenne."""

import math

import config as c
from svg import number, window


def nice_ceiling(value):
    """Sommet d'axe proche du pic, pair pour que la graduation médiane soit entière."""
    value = max(value, 4)
    unit = 10 ** math.floor(math.log10(value))
    tops = (round(step * unit, 6) for step in (1, 1.2, 1.4, 1.6, 2, 2.4, 3, 4, 5, 6, 8, 10))
    return next(int(top) for top in tops if top >= value and top % 2 == 0)


def draw(m, lang, narrow):
    t = c.T[lang]
    months = m["months"]
    values = [n for _, _, n in months]
    average = sum(values) / len(values)
    best = m["best_month"]
    top_value = nice_ceiling(max(values))
    average_label = t["avg_month"].format(v=number(average, lang, 1))
    desc = ". ".join(f"{c.MONTHS[lang][mo - 1]} {y}: {n}" for y, mo, n in months)
    height = 430 if narrow else 310
    cv, pad, top = window(narrow, height, "./monthly.py", t["monthly"], desc, right=average_label)
    cv.text(pad, top + 28, t["monthly"], weight=700)
    if narrow:
        cv.text(pad, top + 50, average_label, fill=c.MUTED)
        x0, x1, y0 = pad + 46, cv.w - pad - 44, top + 64
        for i, (year, month, value) in enumerate(months):
            y = y0 + i * 24
            gold = best and (year, month) == best[:2]
            cv.text(pad, y + 15, c.MONTHS[lang][month - 1][:4].rstrip("."), fill=c.GOLD if gold else c.MUTED)
            length = max(3, value / top_value * (x1 - x0)) if value else 0
            if length:
                cv.rect(x0, y + 3, length, 15, c.GOLD if gold else c.TEAL, 3)
            cv.text(x0 + length + 8, y + 15, number(value, lang), fill=c.GOLD if gold else c.TEXT)
        if average:
            x = x0 + average / top_value * (x1 - x0)
            cv.path(f"M{x:.1f} {y0}V{y0 + 288}", c.CYAN, width=1.5, extra='stroke-dasharray="3 4"')
    else:
        x0, x1 = pad + 40, cv.w - pad
        y0, y1 = top + 62, height - 46
        sy = lambda v: y1 - v / top_value * (y1 - y0)
        for tick in (0, top_value / 2, top_value):
            cv.path(f"M{x0} {sy(tick):.1f}H{x1}", c.BORDER, width=1)
            cv.text(x0 - 8, sy(tick) + 5, number(tick, lang), fill=c.MUTED, anchor="end")
        step = (x1 - x0) / 12
        if average:
            cv.path(f"M{x0} {sy(average):.1f}H{x1}", c.CYAN, width=1.5, extra='stroke-dasharray="4 5"')
        for i, (year, month, value) in enumerate(months):
            cx = x0 + i * step + step / 2
            gold = best and (year, month) == best[:2]
            if value:
                top_bar = min(sy(value), y1 - 3)
                radius = min(4, y1 - top_bar)
                cv.path(f"M{cx - 17:.1f} {y1}V{top_bar + radius:.1f}q0 {-radius} {radius} {-radius}"
                        f"h{34 - 2 * radius}q{radius} 0 {radius} {radius}V{y1}Z",
                        fill=c.GOLD if gold else c.TEAL, extra=f'class="rise" style="animation-delay:{i * .05:.2f}s"')
                cv.text(cx, top_bar - 8, number(value, lang), fill=c.GOLD if gold else c.TEXT,
                        anchor="middle", weight=700, extra='paint-order="stroke" stroke="%s" stroke-width="5"' % c.BG)
            cv.text(cx, y1 + 22, c.MONTHS[lang][month - 1], fill=c.GOLD if gold else c.MUTED, anchor="middle")
    return cv
