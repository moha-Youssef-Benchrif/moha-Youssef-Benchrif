"""Trois séries : total depuis l'origine, série en cours, record."""

import config as c
from svg import day, number, period, window


def _ring(cv, cx, cy, radius, ratio):
    cv.add(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{c.BORDER}" stroke-width="7"/>')
    if ratio:
        cv.add(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{c.TEAL}" stroke-width="7" '
               f'stroke-linecap="round" pathLength="1" stroke-dasharray="{min(ratio, .999):.3f} 1" '
               f'transform="rotate(-90 {cx} {cy})"/>')


def draw(m, lang, narrow):
    t = c.T[lang]
    current, start, _ = m["streaks"]["current"]
    longest, first, last = m["streaks"]["longest"]
    since = t["total_since"].format(d=day(m["first_day"], lang)) if m["first_day"] else t["none_yet"]
    if current:
        now = t["since"].format(d=day(start, lang))
    elif m["streaks"]["last_active"]:
        now = t["last_active"].format(d=day(m["streaks"]["last_active"], lang))
    else:
        now = t["none_yet"]
    desc = (f"{t['total']}: {m['all_time']}, {since}. {t['current']}: {current}, {now}. "
            f"{t['longest']}: {longest} {period(first, last, lang)}.")
    height = 660 if narrow else 262
    cv, pad, top = window(narrow, height, "./streaks.sh", t["current"], desc)

    width = cv.w - 2 * pad if narrow else (cv.w - 2 * pad - 28) / 3
    boxes = [(pad, top + 16 + i * 200) if narrow else (pad + i * (width + 14), top + 16) for i in range(3)]
    panel_h = 188 if narrow else 186
    for i, (x, y) in enumerate(boxes):
        cv.rect(x, y, width, panel_h, c.CARD, 10, c.GOLD if i == 2 and longest else c.BORDER,
                'stroke-opacity=".55"' if i == 2 and longest else "")

    for i, (icon, title, value, sub) in enumerate((
            ("data", t["total"], number(m["all_time"], lang), since),
            ("flame", t["current"], number(current, lang), now),
            ("trophy", t["longest"], number(longest, lang), period(first, last, lang) or t["none_yet"]))):
        x, y = boxes[i]
        mid = x + width / 2
        cv.icon(icon, x + 14, y + 13, color=c.GOLD if i == 2 else c.TEAL)
        cv.text(x + 40, y + 27, title, fill=c.MUTED, max_width=width - 52)
        if i == 1:
            _ring(cv, mid, y + 90, 44, current / longest if longest else 0)
            cv.text(mid, y + 101, value, size=30, weight=700, anchor="middle", max_width=70)
            text = now if current else t["no_streak"]
            cv.text(mid, y + 157, text, fill=c.TEXT if current else c.MUTED, anchor="middle", max_width=width - 16)
            if not current and m["streaks"]["last_active"]:
                cv.text(mid, y + 178, now, fill=c.MUTED, anchor="middle", max_width=width - 16)
        else:
            cv.text(mid, y + 100, value, size=46, fill=c.GOLD, weight=700, anchor="middle", max_width=width - 24)
            unit = t["contributions"] if i == 0 else (t["day"] if longest == 1 else t["days"])
            cv.text(mid, y + 126, unit, anchor="middle")
            cv.text(mid, y + 157, sub, fill=c.MUTED, anchor="middle", max_width=width - 16)
    return cv
