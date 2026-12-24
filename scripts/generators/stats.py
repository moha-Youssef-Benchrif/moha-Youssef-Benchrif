"""Statistiques publiques et répartition du code par langage."""

import config as c
import metrics
from svg import number, window, wrap

ROW = 30
LANGUAGE_ROW = 42


def rows(m, t):
    profile = m["profile"]
    return (
        ("star", t["stars"], profile.get("stars", 0)),
        ("commit", t["commits"], m["breakdown"]["commits"]),
        ("pr", t["prs"], profile.get("pull_requests", 0)),
        ("issue", t["issues"], profile.get("issues", 0)),
        ("repo", t["repos"], profile.get("public_repos", 0)),
        ("code", t["contributed"], profile.get("contributed_to", 0)),
        ("people", t["followers"], profile.get("followers", 0)),
    )


def _figures(cv, m, lang, x, y, width):
    t = c.T[lang]
    cv.text(x, y + 16, t["stats"], weight=700)
    y += 32
    for icon, label, value in rows(m, t):
        cv.icon(icon, x, y + 5, 17)
        cv.text(x + 28, y + 19, label, fill=c.MUTED)
        cv.text(x + width, y + 19, number(value, lang), fill=c.GOLD, weight=700, anchor="end")
        cv.path(f"M{x} {y + ROW - 1}H{x + width}", c.BORDER, width=1, extra='stroke-opacity=".6"')
        y += ROW
    for line in (t["stats_note"], t["stats_note2"]):
        y += 21
        cv.text(x, y, line, fill=c.MUTED, max_width=width)
    return y


def _languages(cv, m, lang, x, y, width):
    t = c.T[lang]
    cv.text(x, y + 16, t["languages"], weight=700)
    y += 32
    shares = metrics.shares(m["languages"], other=t["other"])
    if not shares:
        cv.text(x, y + 20, t["no_data"], fill=c.MUTED)
        y += 32
    for name, _, pct in shares:
        color = c.LANGUAGE_COLORS.get(name, c.OTHER_COLOR)
        label_w = cv.text(x, y + 17, name)
        repos = m["repos"].get(name)
        if repos:
            word = t["repo_one"] if repos == 1 else t["repo_count"].format(n=number(repos, lang))
            cv.text(x + label_w + 12, y + 17, word, fill=c.MUTED)
        cv.text(x + width, y + 17, f"{number(pct, lang, 1)} %", anchor="end", weight=700)
        cv.rect(x, y + 26, width, 8, c.CARD, 4)
        cv.rect(x, y + 26, max(6, width * pct / 100), 8, color, 4,
                extra='stroke="%s" stroke-opacity=".25"' % c.TEXT)
        y += LANGUAGE_ROW
    y += 4
    for note in (t["lang_note"], t["lang_note2"]):
        for line in wrap(note, c.MIN_FONT, width):
            y += 21
            cv.text(x, y, line, fill=c.MUTED)
    return y


def draw(m, lang, narrow):
    t = c.T[lang]
    shares = metrics.shares(m["languages"], other=t["other"])
    desc = (". ".join(f"{label}: {value}" for _, label, value in rows(m, t)) + ". " +
            ". ".join(f"{name} {pct:.1f} %" for name, _, pct in shares))
    title = f"{t['stats']} · {t['languages']}"
    probe = window(narrow, 2000, "./stats.py", title, desc)
    height = _columns(*probe, m, lang, narrow) + 20
    cv, pad, top = window(narrow, height, "./stats.py", title, desc)
    _columns(cv, pad, top, m, lang, narrow)
    if not narrow:
        cv.path(f"M{pad + 354} {top + 24}V{height - 24}", c.BORDER, width=1)
    return cv


def _columns(cv, pad, top, m, lang, narrow):
    """Les deux colonnes (empilées en étroit) ; renvoie le bas du contenu."""
    if narrow:
        width = cv.w - 2 * pad
        bottom = _figures(cv, m, lang, pad, top + 14, width)
        cv.path(f"M{pad} {bottom + 20}H{cv.w - pad}", c.BORDER, width=1)
        return _languages(cv, m, lang, pad, bottom + 36, width)
    return max(_figures(cv, m, lang, pad, top + 16, 330),
               _languages(cv, m, lang, pad + 378, top + 16, cv.w - 2 * pad - 378))
