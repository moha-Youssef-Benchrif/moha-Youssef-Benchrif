"""Boutons de contact (remplacent les badges d'un service tiers)."""

import config as c
from svg import Canvas, width_of

BUTTONS = {"link-linkedin": ("link", "LinkedIn", c.LINKEDIN),
           "link-email": ("mail", "Email", f"mailto:{c.EMAIL}")}


def draw(name):
    icon, label, _ = BUTTONS[name]
    width = int(width_of(label, 16) + 60)
    cv = Canvas(width, 40, label, label)
    cv.rect(.5, .5, width - 1, 39, c.CARD, 8, c.BORDER)
    cv.icon(icon, 14, 11)
    cv.text(42, 25.5, label, size=16, weight=700)
    return cv
