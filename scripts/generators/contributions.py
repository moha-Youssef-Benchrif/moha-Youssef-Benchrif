"""Calendrier des contributions sur les 12 mois civils affichés."""

from datetime import timedelta

import config as c
import metrics
from svg import day, number, period, width_of, window

PITCH_MAX = 14.6


def _column(d, first):
    return ((d - first).days + (first.weekday() + 1) % 7) // 7


def _grid(cv, m, lang, data, x0, y0, pitch):
    """Une grille semaines × jours ; renvoie son bord inférieur."""
    first = data[0][0]
    cell = pitch - 2.4
    for row, label in zip((1, 3, 5), c.WEEKDAYS[lang]):
        cv.text(x0 - 8, y0 + row * pitch + cell - 1, label, fill=c.MUTED, anchor="end")
    last_edge = 0
    for d, _ in data:
        if d.day != 1 and d != first:
            continue
        label = c.MONTHS[lang][d.month - 1].rstrip(".")   # sans point : les 12 mois tiennent
        x = x0 + _column(d, first) * pitch
        if x >= last_edge and x + width_of(label, c.MIN_FONT) <= cv.w - 6:
            cv.text(x, y0 - 8, label, fill=c.MUTED)
            last_edge = x + width_of(label, c.MIN_FONT) + 4
    best = m["best_day"]
    for d, count in data:
        x = x0 + _column(d, first) * pitch
        y = y0 + ((d.weekday() + 1) % 7) * pitch
        level = metrics.level(count, m["thresholds"])
        fill = c.HEAT[level - 1] if level else c.HEAT_EMPTY
        line = c.GOLD if best and d == best[0] else None
        cv.rect(x, y, cell, cell, fill, 2.5, line, 'stroke-width="2"' if line else "")
    bottom = y0 + 7 * pitch
    cv.reserve(x0, y0, x0 + (_column(data[-1][0], first) + 1) * pitch, bottom, "grille")
    return bottom


def _legend(cv, t, right, y):
    x = right - width_of(t["more"], c.MIN_FONT)
    cv.text(x, y, t["more"], fill=c.MUTED)
    for color in reversed((c.HEAT_EMPTY,) + c.HEAT):
        x -= 17
        cv.rect(x, y - 12, 12, 12, color, 2.5)
    cv.text(x - 8, y, t["less"], fill=c.MUTED, anchor="end")


def _breakdown(m, t):
    parts = m["breakdown"]
    words = (("commits", "commits_word"), ("pull_requests", "pr_word"), ("repositories", "repos_word"))
    items = [f"{parts[key]} {t[word]}" for key, word in words if parts[key]]
    rest = parts["issues"] + parts["reviews"] + parts["other"]
    if rest:
        items.append(f"{rest} {t['other_word']}")
    return items


def draw(m, lang, narrow):
    t = c.T[lang]
    span = period(m["start"], m["as_of"], lang)
    items = _breakdown(m, t)
    height = (464 if narrow else 286)
    title = f"{m['total']} {t['contributions']}, {span}"
    cv, pad, top = window(narrow, height, "./contributions.sh", title,
                          f"{title}. {', '.join(items)}. {t['active_days']}: {m['activity_active']}.",
                          right=span)

    big = number(m["total"], lang)
    width = cv.text(pad, top + 38, big, size=28, fill=c.GOLD, weight=700)
    cv.text(pad + width + 8, top + 38, t["contributions"], fill=c.MUTED)
    best = m["best_day"]
    marker = t["best_marker"].format(n=best[1], d=day(best[0], lang, False)) if best else t["no_data"]

    if narrow:
        cv.text(pad, top + 62, span, fill=c.MUTED)
        for i, line in enumerate((" · ".join(items[:2]), " · ".join(items[2:]))):
            if line:
                cv.text(pad, top + 84 + i * 20, line, fill=c.MUTED, max_width=cv.w - 2 * pad)
        y = top + 152
        cut = next((i for i, (d, _) in enumerate(m["series"])
                    if (d.year, d.month) == (m["months"][6][0], m["months"][6][1])), len(m["series"]))
        x0 = pad + 34
        pitch = min(PITCH_MAX, (cv.w - x0 - pad) / 27)
        y = _grid(cv, m, lang, m["series"][:cut], x0, y, pitch) + 34
        y = _grid(cv, m, lang, m["series"][cut:], x0, y, pitch) + 30
        _legend(cv, t, cv.w - pad, y)
        cv.text(pad, y + 26, marker, fill=c.GOLD if best else c.MUTED, max_width=cv.w - 2 * pad)
    else:
        if items:
            cv.text(cv.w - pad, top + 38, " · ".join(items), fill=c.MUTED, anchor="end")
        x0 = pad + 36
        pitch = (cv.w - x0 - pad) / 53
        bottom = _grid(cv, m, lang, m["series"], x0, top + 86, pitch)
        cv.text(pad, bottom + 34, marker, fill=c.GOLD if best else c.MUTED, max_width=420)
        _legend(cv, t, cv.w - pad, bottom + 34)
    return cv
