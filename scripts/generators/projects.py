"""Une carte par projet : nom, problème, solution, méthodes, outils, statut."""

import config as c
from svg import window, wrap


def draw(project, lang, narrow):
    t = c.T[lang]
    pad = c.PAD_NARROW if narrow else c.PAD_WIDE
    width = (c.NARROW if narrow else c.WIDE) - 2 * pad
    label_w = 0 if narrow else 112
    blocks = (("problem", project["problem"][lang], c.TEXT), ("solution", project["solution"][lang], c.TEXT),
              ("algorithms", project["algorithms"], c.TEAL), ("tools", project["tech"], c.MUTED))
    wrapped = [(key, wrap(text, c.MIN_FONT, width - label_w), color) for key, text, color in blocks]
    head = 20 if narrow else 0
    height = 44 + 70 + (22 if narrow else 0) + sum(head + len(lines) * 21 + 8 for _, lines, _ in wrapped) + 12
    name, status = project["name"][lang], project["status"][lang]
    desc = f"{name}. {project['problem'][lang]} {project['solution'][lang]} {project['tech']}. {status}."
    command = f"cat {project['slug']}.md"
    cv, pad, top = window(narrow, height, command, name, desc, right=project["repo"])

    cv.text(pad, top + 36, name, size=21, fill=c.GOLD, weight=700, max_width=width)
    live = bool(project["demo"])
    status_w = len(status) * c.MIN_FONT * c.MONO_EM + 38
    status_x, status_y = (pad, top + 48) if narrow else (cv.w - pad - status_w, top + 18)
    if not narrow and pad + len(name) * 21 * c.MONO_EM > status_x - 12:
        status_y = top + 46
    cv.rect(status_x, status_y, status_w, 26, c.CARD, 13, c.BORDER)
    cv.add(f'<circle cx="{status_x + 15:g}" cy="{status_y + 13}" r="4" fill="{c.POS if live else c.GOLD}"/>')
    cv.text(status_x + (status_w + 14) / 2, status_y + 18, status, anchor="middle")

    y = top + 70 + (22 if narrow else 0)
    for key, lines, color in wrapped:
        cv.text(pad, y + 14, t[key], fill=c.MUTED, weight=700)
        y += head
        for line in lines:
            cv.text(pad + label_w, y + 14, line, fill=color)
            y += 21
        y += 8
    return cv
