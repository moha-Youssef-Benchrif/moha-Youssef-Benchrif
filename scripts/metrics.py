"""Calculs purs du profil (aucun réseau, aucun rendu).

Fenêtre unique : 12 mois civils, mois courant inclus. Total, heatmap, jours
actifs et barres mensuelles portent tous sur elle, donc ils s'additionnent.
"""

import re
from datetime import date, timedelta
from pathlib import PurePosixPath

import config

_EXCLUDED = tuple(re.compile(p, re.I) for p in config.EXCLUDED_PATHS)


def window_start(as_of):
    month = as_of.month - 11
    year = as_of.year
    if month < 1:
        month += 12
        year -= 1
    return date(year, month, 1)


def series(days, start, end):
    """Un (jour, total) par date de start à end, zéros compris."""
    span = (end - start).days + 1
    return [(d, days.get(d.isoformat(), 0)) for d in (start + timedelta(i) for i in range(span))]


def streaks(data):
    """Séries (longueur, début, fin). Aujourd'hui sans activité ne rompt rien."""
    longest = (0, None, None)
    length, begin = 0, None
    last_active = None
    for day, count in data:
        if count:
            begin = begin if length else day
            length += 1
            last_active = day
            if length > longest[0]:
                longest = (length, begin, day)
        else:
            length = 0
    tail = data[:-1] if data and not data[-1][1] else data
    current, start, end = 0, None, None
    for day, count in reversed(tail):
        if not count:
            break
        current += 1
        start, end = day, end or day
    return {"current": (current, start, end), "longest": longest, "last_active": last_active}


def trend(data, n=30):
    recent = sum(c for _, c in data[-n:])
    previous = sum(c for _, c in data[-2 * n:-n])
    pct = round((recent - previous) / previous * 100, 1) if previous else None
    return {"recent": recent, "previous": previous, "delta": recent - previous, "pct": pct}


def monthly(data):
    buckets = {}
    for day, count in data:
        key = (day.year, day.month)
        buckets[key] = buckets.get(key, 0) + count
    return [(y, m, total) for (y, m), total in sorted(buckets.items())]


def activity(data):
    active = sum(1 for _, c in data if c)
    total = sum(c for _, c in data)
    return {"active": active, "span": len(data),
            "rate": active / len(data) if data else 0.0,
            "average": total / active if active else 0.0}


def best_day(data):
    active = [(d, c) for d, c in data if c]
    return max(active, key=lambda item: (item[1], item[0])) if active else None


def best_month(months):
    active = [m for m in months if m[2]]
    return max(active, key=lambda m: (m[2], m[0], m[1])) if active else None


def level_thresholds(data):
    """Quartiles des jours actifs : un pic isolé n'écrase pas les autres jours."""
    counts = sorted(c for _, c in data if c)
    if not counts:
        return (1, 2, 3)
    return tuple(counts[(len(counts) * q + 3) // 4 - 1] for q in (1, 2, 3))  # rang plafond


def level(count, thresholds):
    if not count:
        return 0
    return 1 + sum(count > t for t in thresholds)


def classify(path):
    """Langage d'un fichier source, ou None s'il est généré, tiers ou non codé."""
    if any(p.search(path) for p in _EXCLUDED):
        return None
    name = PurePosixPath(path).name.lower()
    return config.FILENAMES.get(name) or config.EXTENSIONS.get(PurePosixPath(name).suffix)


def shares(sizes, top=config.TOP_LANGUAGES, other="Other", floor=1.0):
    """[(langage, octets, %)] décroissant ; la queue et les parts sous floor % sont regroupées."""
    total = sum(sizes.values())
    if not total:
        return []
    ranked = sorted(sizes.items(), key=lambda kv: (-kv[1], kv[0]))
    head = [kv for kv in ranked[:top] if kv[1] / total * 100 >= floor]
    tail = ranked[len(head):]
    if tail:
        head.append((other, sum(v for _, v in tail)))
    return [(name, size, size / total * 100) for name, size in head]


def summarize(snapshot):
    """Tous les chiffres affichés, dérivés d'un instantané de l'API."""
    as_of = date.fromisoformat(snapshot["as_of"])
    days = snapshot.get("days", {})
    active = sorted(k for k, v in days.items() if v and k <= snapshot["as_of"])
    first = date.fromisoformat(active[0]) if active else None
    start = window_start(as_of)
    data = series(days, start, as_of)
    everything = series(days, first or start, as_of)

    totals = snapshot.get("window_totals", {})
    total = sum(c for _, c in data)
    parts = {k: totals.get(k, 0) for k in ("commits", "pull_requests", "issues", "reviews", "repositories")}
    parts["other"] = max(0, total - sum(parts.values()))   # ex. contributions privées

    months = monthly(data)
    return {
        "as_of": as_of, "start": start, "first_day": first,
        "series": data, "total": total, "breakdown": parts,
        "all_time": sum(c for _, c in everything),
        "streaks": streaks(everything),
        "trend": trend(everything),
        "months": months, "best_month": best_month(months),
        "best_day": best_day(data),
        **{f"activity_{k}": v for k, v in activity(data).items()},
        "thresholds": level_thresholds(data),
        "profile": snapshot.get("profile", {}),
        "languages": snapshot.get("languages", {}),
        "repos": snapshot.get("repos", {}),
    }
