"""Pages README (anglais et français) et bloc « chiffres en texte »."""

from html import escape

import config as c
import metrics
from svg import day, number, period

REPO = f"https://github.com/{c.LOGIN}"

P = {
    "en": {
        "switch": '<a href="README.fr.md">Version française</a>',
        "intro": "I am a <strong>Financial Engineering</strong> student (5th year, EMSI Tanger). I work on one precise "
                 "problem: scattered financial data that is hard to read and hard to defend in front of a "
                 "decision-maker. My method: clean data, clear indicators, results you can explain in one sentence.",
        "where": "Tangier, Morocco · Open to opportunities",
        "h_about": "whoami", "h_projects": "Featured projects", "h_activity": "Activity",
        "h_stats": "Statistics and languages", "h_stack": "Tech stack", "h_method": "Method",
        "h_contact": "Let's work together",
        "contact": "Internship, open-source collaboration or data analysis project: if you have a dataset and a "
                   "decision to inform, write to me.",
        "repo": "Repository", "demo": "Live demo", "more": "More projects", "project": "Project",
        "about": "What it is", "figures": "Activity figures as text",
        "alt": {
            "banner": "Mohamed Youssef Benchrif, Financial Engineering student. Quantitative Finance, Data Science, "
                      "Software Engineering.",
            "identity": "Terminal whoami: ASCII portrait, education, location, interests and current status.",
            "contributions": "Contribution calendar of the last 12 months. Figures are listed below as text.",
            "dashboard": "Six indicators: last 30 days, longest streak, last 12 months, active days, best day, "
                         "average per active day.",
            "monthly": "Bar chart of monthly contributions over 12 months, with the best month and the average.",
            "streak": "Total contributions, current streak and longest streak.",
            "stats": "Public GitHub statistics and share of source code by language.",
            "stack": "Technologies grouped by domain.",
            "methodology": "Method in five steps: need, data, analysis, visualisation, decision.",
        },
    },
    "fr": {
        "switch": '<a href="README.md">English version</a>',
        "intro": "Élève ingénieur en <strong>Ingénierie Financière</strong> (5ᵉ année, EMSI Tanger). Je résous un "
                 "problème précis : des données financières dispersées, difficiles à lire et à défendre devant un "
                 "décideur. Ma méthode : des données propres, des indicateurs clairs, des résultats que l'on peut "
                 "expliquer en une phrase.",
        "where": "Tanger, Maroc · Ouvert aux opportunités",
        "h_about": "whoami", "h_projects": "Projets phares", "h_activity": "Activité",
        "h_stats": "Statistiques et langages", "h_stack": "Technologies", "h_method": "Méthodologie",
        "h_contact": "Travaillons ensemble",
        "contact": "Stage, collaboration open source ou mission d'analyse de données : si vous avez un jeu de données "
                   "et une décision à éclairer, écrivez-moi.",
        "repo": "Dépôt", "demo": "Démo", "more": "Autres projets", "project": "Projet",
        "about": "En bref", "figures": "Chiffres d'activité en texte",
        "alt": {
            "banner": "Mohamed Youssef Benchrif, élève ingénieur en Ingénierie Financière. Finance quantitative, "
                      "Data Science, génie logiciel.",
            "identity": "Terminal whoami : portrait ASCII, formation, ville, centres d'intérêt et situation.",
            "contributions": "Calendrier des contributions des 12 derniers mois. Les chiffres sont repris en texte.",
            "dashboard": "Six indicateurs : 30 derniers jours, plus longue série, 12 derniers mois, jours actifs, "
                         "meilleure journée, moyenne par jour actif.",
            "monthly": "Histogramme des contributions mensuelles sur 12 mois, avec le meilleur mois et la moyenne.",
            "streak": "Contributions totales, série en cours et plus longue série.",
            "stats": "Statistiques GitHub publiques et répartition du code par langage.",
            "stack": "Technologies classées par domaine.",
            "methodology": "Méthode en cinq étapes : besoin, données, analyse, visualisation, décision.",
        },
    },
}


def _picture(name, lang, alt):
    folder = "assets" if lang == "en" else "assets/fr"
    return (f'<picture>\n  <source media="(max-width: {c.BREAKPOINT}px)" srcset="{folder}/{name}-narrow.svg">\n'
            f'  <img src="{folder}/{name}.svg" alt="{escape(alt)}">\n</picture>')


def _centered(html):
    # Les panneaux gardent leur taille propre (846 ou 360) : GitHub les réduit au besoin, sans jamais les agrandir.
    return f'<p align="center">\n{html}\n</p>'


def _buttons():
    return (f'<a href="{c.LINKEDIN}"><img src="assets/link-linkedin.svg" height="40" alt="LinkedIn"></a>\n'
            f'<a href="mailto:{c.EMAIL}"><img src="assets/link-email.svg" height="40" alt="Email"></a>')


def _projects(lang):
    t = P[lang]
    out = []
    for project in c.PROJECTS:
        repo = f"{REPO}/{project['repo']}"
        links = [f'<a href="{repo}">{t["repo"]}</a>']
        if project["demo"]:
            links.insert(0, f'<a href="{project["demo"]}">{t["demo"]}</a>')
        alt = f"{project['name'][lang]} — {project['problem'][lang]} {project['solution'][lang]}"
        card = f'<a href="{project["demo"] or repo}">\n{_picture("project-" + project["slug"], lang, alt)}\n</a>'
        out.append(f'{_centered(card)}\n<p align="right">{" · ".join(links)}</p>')
    rows = []
    for repo, demo, about in c.OTHER_PROJECTS:
        link = f"[{repo}]({REPO}/{repo})" + (f" · [{t['demo']}]({demo})" if demo else "")
        rows.append(f"| {link} | {about[lang]} |")
    out.append(f"### {t['more']}\n\n| {t['project']} | {t['about']} |\n|---|---|\n" + "\n".join(rows))
    return "\n\n".join(out)


def page(lang):
    t = P[lang]
    picture = lambda name: _centered(_picture(name, lang, t["alt"][name]))
    sections = (
        f"{picture('banner')}\n\n<p align=\"right\">{t['switch']}</p>",
        f"<p>{t['intro']}</p>\n\n<p>{t['where']}</p>\n\n{_buttons()}",
        f"## {t['h_about']}\n\n{picture('identity')}",
        f"## {t['h_projects']}\n\n{_projects(lang)}",
        f"## {t['h_activity']}\n\n" + "\n\n".join(picture(n) for n in ("contributions", "dashboard", "monthly", "streak"))
        + "\n\n<!-- data:start -->\n<!-- data:end -->",
        f"## {t['h_stats']}\n\n{picture('stats')}",
        f"## {t['h_stack']}\n\n{picture('stack')}",
        f"## {t['h_method']}\n\n{picture('methodology')}",
        f"## {t['h_contact']}\n\n<p>{t['contact']}</p>\n\n{_buttons()}",
    )
    return "\n\n".join(sections) + "\n"


def data_block(m, lang):
    """Équivalent texte des graphiques (lecteurs d'écran, copier-coller)."""
    t, words = c.T[lang], P[lang]
    parts = m["breakdown"]
    trend, best = m["trend"], m["best_day"]
    current = m["streaks"]["current"][0]
    length, first, last = m["streaks"]["longest"]
    shares = metrics.shares(m["languages"], other=t["other"])
    delta = f"+{trend['delta']}" if trend["delta"] > 0 else str(trend["delta"])
    rows = [
        (t["last12"], f"{m['total']} ({period(m['start'], m['as_of'], lang)}) — {parts['commits']} commits, "
                      f"{parts['pull_requests']} {t['pr_word']}, {parts['repositories']} {t['repos_word']}"),
        (t["last30"], f"{trend['recent']} ({t['vs_prev'].format(delta=delta)})"),
        (t["active_days"], f"{m['activity_active']} {t['of_days'].format(n=m['activity_span'])}"),
        (t["best_day"], f"{best[1]} ({day(best[0], lang)})" if best else "0"),
        (t["current"], f"{current}"),
        (t["longest"], f"{length} ({period(first, last, lang)})" if length else "0"),
        (t["total"], f"{m['all_time']}" + (f" ({t['total_since'].format(d=day(m['first_day'], lang))})"
                                           if m["first_day"] else "")),
        (t["languages"], ", ".join(f"{name} {number(pct, lang, 1)} %" for name, _, pct in shares)),
    ]
    table = "\n".join(f"| {label} | {value} |" for label, value in rows)
    head = f"| | {t['as_of'].format(d=day(m['as_of'], lang))} |\n|---|---|"
    return f"<details>\n<summary>{words['figures']}</summary>\n\n{head}\n{table}\n\n</details>"
