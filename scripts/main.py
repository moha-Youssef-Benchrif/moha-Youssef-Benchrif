"""Génère le profil : collecte, calcul, rendu, validation, puis écriture.

    python scripts/main.py               collecte et régénère si les chiffres ont changé
    python scripts/main.py --from-cache  régénère à partir de assets/data.json
    python scripts/main.py --readme      réécrit aussi README.md et README.fr.md depuis les modèles

Rien n'est écrit tant que tout n'a pas été rendu et validé : en cas d'erreur,
le dernier rendu valide reste en place.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import config  # noqa: E402
import github_api  # noqa: E402
import metrics  # noqa: E402
from generators import (banner, contributions, dashboard, identity, links, methodology,  # noqa: E402
                        monthly, projects, stack, stats, streak)
from generators import readme as pages  # noqa: E402

READMES = (("en", "README.md"), ("fr", "README.fr.md"))
BLOCK = re.compile(r"(<!-- data:start -->\n).*?(\n?<!-- data:end -->)", re.S)
# figures qui déterminent si un nouveau rendu est utile (la date seule ne suffit pas)
FIGURES = ("start", "first_day", "total", "breakdown", "all_time", "months", "best_month", "best_day",
           "activity_active", "activity_average", "streaks", "trend", "profile", "languages", "repos")


def canvases(m, lang, narrow):
    panels = {"banner": banner, "identity": identity, "contributions": contributions, "dashboard": dashboard,
              "monthly": monthly, "streak": streak, "stats": stats, "stack": stack, "methodology": methodology}
    result = {name: module.draw(m, lang, narrow) for name, module in panels.items()}
    for project in config.PROJECTS:
        result[f"project-{project['slug']}"] = projects.draw(project, lang, narrow)
    if not narrow and lang == "en":
        result.update({name: links.draw(name) for name in links.BUTTONS})
    return result


def render(m):
    files = {}
    for lang in config.LANGS:
        folder = "assets" if lang == "en" else f"assets/{lang}"
        for narrow in (False, True):
            for name, canvas in canvases(m, lang, narrow).items():
                svg = canvas.svg()
                ET.fromstring(svg)   # un SVG mal formé arrête tout avant l'écriture
                files[f"{folder}/{name}{'-narrow' if narrow else ''}.svg"] = svg
    return files


def fingerprint(m):
    figures = {key: m[key] for key in FIGURES}
    figures["days"] = {d.isoformat(): n for d, n in m["series"] if n}
    digest = hashlib.sha256(json.dumps(figures, sort_keys=True, default=str).encode())
    for source in sorted(SCRIPTS.rglob("*.py")) + [identity.PORTRAIT]:
        digest.update(source.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def replace_block(text, block):
    return BLOCK.sub(lambda match: f"{match[1]}{block}\n<!-- data:end -->", text)


def _read(path):
    return path.read_text("utf-8") if path.is_file() else None


def build(root, snapshot, readme=False, force=False):
    """Écrit ce qui a changé et renvoie la liste des chemins relatifs écrits."""
    m = metrics.summarize(snapshot)
    stored = _read(root / "assets" / "data.json")
    print_ = fingerprint(m)
    files = render(m)
    if not (force or readme) and stored and json.loads(stored).get("fingerprint") == print_ \
            and all((root / path).is_file() for path in files):
        return []
    files["assets/data.json"] = json.dumps(dict(snapshot, fingerprint=print_), indent=1, ensure_ascii=False) + "\n"
    for lang, name in READMES:
        current = _read(root / name)
        text = pages.page(lang) if readme or current is None else current
        files[name] = replace_block(text, pages.data_block(m, lang))

    changed = {path: text for path, text in files.items() if _read(root / path) != text}
    staged = []
    for path, text in changed.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + ".tmp")
        temporary.write_text(text, encoding="utf-8", newline="\n")
        staged.append((temporary, target))
    for temporary, target in staged:
        os.replace(temporary, target)
    return sorted(changed)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from-cache", action="store_true")
    parser.add_argument("--readme", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--root", type=Path, default=SCRIPTS.parent)
    args = parser.parse_args(argv)
    try:
        if args.from_cache:
            snapshot = json.loads((args.root / "assets" / "data.json").read_text("utf-8"))
            snapshot.pop("fingerprint", None)
        else:
            gql, rest = github_api.transport()
            snapshot = github_api.build_snapshot(gql, rest, config.LOGIN, datetime.now(timezone.utc).date())
        written = build(args.root, snapshot, readme=args.readme, force=args.force or args.from_cache)
    except (github_api.ApiError, OSError, ValueError) as error:
        print(f"Échec, rendu précédent conservé : {error}", file=sys.stderr)
        return 1
    print(f"{len(written)} fichier(s) écrit(s)" if written else "Chiffres inchangés : rien à écrire")
    return 0


if __name__ == "__main__":
    sys.exit(main())
