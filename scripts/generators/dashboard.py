"""Six indicateurs, chacun avec sa mini-visualisation."""

import config as c
import metrics
from svg import day, number, period, window


def _short(value, lang):
    """Au-delà de 9 999, « 27k » : la carte garde la place pour l'unité."""
    return f"{value / 1000:.0f}k" if value >= 10_000 else number(value, lang)


def _bars(cv, x, y, w, h, values, color, highlight=None):
    peak = max(values, default=0)
    step = w / max(len(values), 1)
    for i, value in enumerate(values):
        height = max(2, value / peak * h) if value else 2
        fill = c.GOLD if i == highlight else (color if value else c.BORDER)
        cv.rect(x + i * step, y + h - height, max(1.5, step - 2), height, fill, 1.5)
    cv.reserve(x, y, x + w, y + h, "mini")


def _spark(cv, m, x, y, w, h):
    _bars(cv, x, y, w, h, [n for _, n in m["series"][-30:]], c.TEAL)


def _months(cv, m, x, y, w, h):
    values = [n for _, _, n in m["months"]]
    best = values.index(max(values)) if m["best_month"] else None
    _bars(cv, x, y, w, h, values, c.TEAL, best)


def _run(cv, m, x, y, w, h):
    length = m["streaks"]["longest"][0]
    slots = max(14, length)
    step = w / slots
    for i in range(slots):
        cv.rect(x + i * step, y + h - 10, max(1, step - 3), 10, c.TEAL if i < length else c.BORDER, 2)
    cv.reserve(x, y, x + w, y + h, "mini")


def _rate(cv, m, x, y, w, h):
    cv.rect(x, y + h - 10, w, 10, c.BORDER, 5)
    if m["activity_rate"]:
        cv.rect(x, y + h - 10, max(10, w * m["activity_rate"]), 10, c.TEAL, 5)
    cv.reserve(x, y, x + w, y + h, "mini")


def _around_best(cv, m, x, y, w, h):
    counts = [n for _, n in m["series"]]
    best = m["best_day"]
    index = next((i for i, (d, _) in enumerate(m["series"]) if best and d == best[0]), len(counts) - 1)
    start = max(0, min(index - 6, len(counts) - 13))
    _bars(cv, x, y, w, h, counts[start:start + 13], c.TEAL, index - start if best else None)


def _levels(cv, m, x, y, w, h):
    """Répartition des jours actifs par intensité."""
    counts = [0, 0, 0, 0]
    for _, n in m["series"]:
        if n:
            counts[metrics.level(n, m["thresholds"]) - 1] += 1
    total = sum(counts)
    left = x
    for count, color in zip(counts, c.HEAT):
        if count:
            share = w * count / total
            cv.rect(left, y + h - 10, max(2, share - 2), 10, color, 2)
            left += share
    if not total:
        cv.rect(x, y + h - 10, w, 10, c.BORDER, 5)
    cv.reserve(x, y, x + w, y + h, "mini")


def cards(m, lang):
    t = c.T[lang]
    trend, best = m["trend"], m["best_day"]
    length, start, end = m["streaks"]["longest"]
    delta = trend["delta"]
    sign = f"+{number(delta, lang)}" if delta > 0 else number(delta, lang)
    rate = number(m["activity_rate"] * 100, lang, 1)
    return (
        ("calendar", t["last30"], _short(trend["recent"], lang), t["contributions"],
         (t["vs_prev"].format(delta=sign), c.POS if delta > 0 else c.NEG if delta < 0 else c.MUTED), _spark),
        ("flame", t["longest"], number(length, lang), t["days"] if length != 1 else t["day"],
         (period(start, end, lang) or t["none_yet"], c.MUTED), _run),
        ("bars", t["last12"], _short(m["total"], lang), t["contributions"],
         (period(m["start"], m["as_of"], lang), c.MUTED), _months),
        ("check", t["active_days"], number(m["activity_active"], lang),
         t["days"] if m["activity_active"] != 1 else t["day"],
         (f"{rate} % · {t['of_days'].format(n=m['activity_span'])}", c.MUTED), _rate),
        ("trophy", t["best_day"], _short(best[1], lang) if best else "0", t["contributions"],
         (day(best[0], lang) if best else t["none_yet"], c.MUTED), _around_best),
        ("gauge", t["per_active"], number(m["activity_average"], lang, 1 if m["activity_average"] < 1000 else 0), t["contributions"],
         (t["average_of"].format(n=m["activity_active"]), c.MUTED), _levels),
    )


def draw(m, lang, narrow):
    t = c.T[lang]
    items = cards(m, lang)
    columns, card_h, gap = (1, 112, 12) if narrow else (3, 148, 14)
    rows = len(items) // columns
    height = 44 + 16 + rows * card_h + (rows - 1) * gap + 18
    desc = " ".join(f"{title}: {value} {unit}." for _, title, value, unit, _, _ in items)
    cv, pad, top = window(narrow, height, "./dashboard.py", t["last12"], desc,
                          right=t["as_of"].format(d=day(m["as_of"], lang)))
    width = (cv.w - 2 * pad - (columns - 1) * gap) / columns
    for i, (icon, title, value, unit, (sub, sub_color), mini) in enumerate(items):
        x = pad + (i % columns) * (width + gap)
        y = top + 16 + (i // columns) * (card_h + gap)
        cv.rect(x, y, width, card_h, c.CARD, 10, c.BORDER, f'class="rise" style="animation-delay:{i * .08:.2f}s"')
        cv.icon(icon, x + 14, y + 13)
        cv.text(x + 40, y + 27, title, fill=c.MUTED, max_width=width - 52)
        value_w = cv.text(x + 14, y + 68, value, size=34 if len(value) <= 4 else 28, fill=c.GOLD, weight=700)
        unit_w = width - value_w - 36
        if narrow:
            unit_w = min(unit_w, width - 122 - value_w)
        cv.text(x + 22 + value_w, y + 68, unit, max_width=unit_w)
        if narrow:
            cv.text(x + 14, y + 96, sub, fill=sub_color, max_width=width - 28)
            mini(cv, m, x + width - 92, y + 40, 80, 32)
        else:
            cv.text(x + 14, y + 94, sub, fill=sub_color, max_width=width - 24)
            mini(cv, m, x + 14, y + 106, width - 28, 30)
    return cv
