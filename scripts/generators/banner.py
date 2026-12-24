"""Bannière : identité, et un décor de finance quantitative sans aucun chiffre."""

import math
import random

import config as c
from svg import Canvas

FORMULAS = (
    "C = S₀Φ(d₁) − K·e^(−rT)Φ(d₂)",     # Black-Scholes
    "P(L > VaR_α) = 1 − α",             # Value at Risk
    "Ê[f(X)] = (1/N) Σ f(Xᵢ)",          # Monte Carlo
    "min wᵀΣw  s.t. wᵀμ ≥ r*",          # portefeuille
    "S = (R_p − R_f) / σ_p",            # ratio de Sharpe
)


def _background(cv, w, h):
    cv.defs.append(
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c.BG}"/>'
        f'<stop offset="1" stop-color="{c.BG2}"/></linearGradient>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{c.CYAN}" stop-opacity=".14"/>'
        f'<stop offset="1" stop-color="{c.CYAN}" stop-opacity="0"/></radialGradient>'
        f'<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
        f'<path d="M28 0H0V28" fill="none" stroke="{c.BORDER}" stroke-opacity=".55"/></pattern>'
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{c.RADIUS}"/></clipPath>')
    cv.add(f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/>'
           f'<rect width="{w}" height="{h}" fill="url(#grid)"/>'
           f'<circle cx="{w * .82:g}" cy="{h * .4:g}" r="{h * .75:g}" fill="url(#glow)"/></g>')
    cv.rect(.5, .5, w - 1, h - 1, rx=c.RADIUS, stroke=c.BORDER)


def _network(cv, x, y, w, h, seed=5):
    rng = random.Random(seed)
    nodes = [(x + rng.random() * w, y + rng.random() * h) for _ in range(14)]
    links = "".join(f"M{a:.0f} {b:.0f}L{d:.0f} {e:.0f}" for i, (a, b) in enumerate(nodes)
                    for d, e in nodes[i + 1:] if math.dist((a, b), (d, e)) < w * .3)
    cv.path(links, c.CYAN, width=.8, extra='stroke-opacity=".22" aria-hidden="true"')
    for a, b in nodes:
        cv.add(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="1.8" fill="{c.CYAN}" fill-opacity=".5"/>')


def _candles(cv, x, y, w, h, n=18, seed=9):
    rng = random.Random(seed)
    price, candles = 30.0, []
    for _ in range(n):
        close = price + rng.gauss(2.0, 5.5)
        candles.append((price, close, max(price, close) + rng.random() * 4, min(price, close) - rng.random() * 4))
        price = close
    low, high = min(k[3] for k in candles), max(k[2] for k in candles)
    sy = lambda v: y + h - (v - low) / (high - low) * h
    step = w / n
    averages = []
    for i, (opened, closed, top, bottom) in enumerate(candles):
        cx = x + i * step + step / 2
        color = c.TEAL if closed >= opened else c.MUTED
        cv.path(f"M{cx:.1f} {sy(top):.1f}V{sy(bottom):.1f}", color, width=1, extra='stroke-opacity=".6"')
        cv.rect(cx - step * .3, min(sy(opened), sy(closed)), step * .6, max(1.5, abs(sy(opened) - sy(closed))),
                color, 1, extra='fill-opacity=".55"')
        window_ = candles[max(0, i - 4):i + 1]
        averages.append((cx, sy(sum(k[1] for k in window_) / len(window_))))
    cv.path("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in averages), c.GOLD, width=2,
            extra='class="draw" pathLength="1"')


def _density(cv, x, y, w, h):
    """Loi normale avec sa queue de perte ombrée (la VaR)."""
    f = lambda t: math.exp(-t * t / 2)
    pts = [(x + (t + 3.2) / 6.4 * w, y + h - f(t) * h) for t in (i / 10 - 3.2 for i in range(65))]
    curve = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
    tail = [p for p in pts if p[0] <= x + (3.2 - 1.645) / 6.4 * w]
    cv.path("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in tail) + f"L{tail[-1][0]:.1f} {y + h}L{x} {y + h}Z",
            fill=c.GOLD, extra='fill-opacity=".3"')
    cv.path(curve, c.CYAN, width=1.5, extra='stroke-opacity=".8"')
    cv.path(f"M{x} {y + h}H{x + w}", c.BORDER, width=1)


def _command(cv, x, y, lines):
    """Ligne de commande tapée une fois, curseur clignotant. Lisible sans animation."""
    for i, line in enumerate(lines):
        prefix = "$ " if i == 0 else "  "
        cursor = [(" █", c.TEAL, "blink")] if i == len(lines) - 1 else []
        width = cv.spans(x, y + i * 22, [(prefix, c.TEAL), (line, c.TEXT)] + cursor)
        chars = len(prefix + line) + 2 * len(cursor)
        cv.defs.append(f'<clipPath id="type{i}"><rect class="type{i}" x="{x}" y="{y + i * 22 - 16}" '
                       f'width="{width + 2:.0f}" height="22"/></clipPath>')
        cv.body[-1] = f'<g clip-path="url(#type{i})">{cv.body[-1]}</g>'
        cv.css.append(f".type{i}{{animation:type{i} {chars * .03:.2f}s steps({chars}) {.4 + i * 1.0:.1f}s backwards}}"
                      f"@keyframes type{i}{{from{{width:0}}}}")


def draw(m, lang, narrow):
    t = c.T[lang]
    title = f"{c.NAME} — {t['role']}"
    desc = f"{t['role']}. {', '.join(t['focus'])}. {t['motto']}."
    return _narrow(t, title, desc) if narrow else _wide(t, title, desc)


def _wide(t, title, desc):
    w, h = c.WIDE, 320
    cv = Canvas(w, h, title, desc)
    _background(cv, w, h)
    _network(cv, 420, 200, 160, 42)
    for i, formula in enumerate(FORMULAS):
        cv.text(w - 24, 40 + i * 24, formula, size=12.5, fill=c.MUTED, anchor="end", deco=True,
                extra='fill-opacity=".62"')
    _density(cv, 604, 170, 218, 44)
    _candles(cv, 604, 228, 218, 68)
    cv.text(32, 92, c.NAME, size=36, weight=700, max_width=540, cls="rise")
    cv.rect(32, 112, 64, 3, c.GOLD, 1.5)
    cv.text(32, 152, t["role"], size=21, fill=c.TEAL, weight=700, max_width=540)
    cv.text(32, 188, " • ".join(t["focus"]), max_width=548)
    cv.text(32, 216, "EMSI Tanger  ·  " + t["location"].split(", ")[-1], fill=c.MUTED)
    cv.path("M32 252H560", c.BORDER, width=1)
    _command(cv, 32, 284, [f'echo "{t["motto"]}"'])
    return cv


def _narrow(t, title, desc):
    w, h = c.NARROW, 500
    cv = Canvas(w, h, title, desc)
    _background(cv, w, h)
    _network(cv, 236, 14, 146, 40)
    first, last = c.NAME.rsplit(" ", 1)
    cv.text(22, 72, first, size=34, weight=700, max_width=356)
    cv.text(22, 114, last, size=34, weight=700)
    cv.rect(22, 132, 64, 3, c.GOLD, 1.5)
    role = t["role"].split()
    if len(t["role"]) * 17 * c.MONO_EM > 356:
        cv.text(22, 168, " ".join(role[:3]), size=17, fill=c.TEAL, weight=700, max_width=356)
        cv.text(22, 190, " ".join(role[3:]), size=17, fill=c.TEAL, weight=700, max_width=356)
    else:
        cv.text(22, 176, t["role"], size=17, fill=c.TEAL, weight=700, max_width=356)
    for i, item in enumerate(t["focus"]):
        cv.text(22, 220 + i * 24, "• " + item)
    for i, formula in enumerate((FORMULAS[0], FORMULAS[4])):
        cv.text(w - 22, 298 + i * 20, formula, size=12.5, fill=c.MUTED, anchor="end", deco=True,
                extra='fill-opacity=".62"')
    _density(cv, 22, 340, 150, 52)
    _candles(cv, 196, 330, 182, 66, n=14)
    cv.path("M22 414H378", c.BORDER, width=1)
    words, lines = t["motto"].split(), [""]
    for word in words:
        if len(lines[-1]) + len(word) > 28:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    quoted = [f'echo "{lines[0]}'] + lines[1:]
    quoted[-1] += '"'
    _command(cv, 22, 446, quoted)
    return cv
