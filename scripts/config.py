"""Réglages uniques du profil : identité, couleurs, tailles, textes, projets.

Tout ce qui se change « à la main » est ici. Les chiffres, eux, viennent de
l'API GitHub et ne sont jamais écrits dans ce fichier.
"""

LOGIN = "moha-Youssef-Benchrif"
NAME = "Mohamed Youssef Benchrif"
EMAIL = "yussefnegotiumx@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/mohamed-youssef-915796250/"
LANGS = ("en", "fr")

# ----------------------------------------------------------------- couleurs
BG = "#0D1117"
BG2 = "#101B2D"
CARD = "#112238"
BORDER = "#21354A"
TEAL = "#2DD4BF"
CYAN = "#22D3EE"
GOLD = "#F5C76B"
TEXT = "#F0F6FC"
MUTED = "#94A3B8"
POS = "#34D399"
NEG = "#F87171"
# heatmap : une seule teinte, du plus sombre au plus clair
HEAT_EMPTY = "#1C2D44"
HEAT = ("#155E57", "#0F9488", "#2DD4BF", "#A7F3E4")

# --------------------------------------------------------------- typographie
MONO = ("'JetBrains Mono','Fira Code','IBM Plex Mono',ui-monospace,SFMono-Regular,"
        "Menlo,Consolas,'Liberation Mono',monospace")
SANS = "Inter,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO_EM = 0.6    # largeur d'un caractère, cas le plus large des polices ci-dessus
SANS_EM = 0.56   # estimation haute pour les polices sans empattement

# ----------------------------------------------------------------- formats
# Colonne README mesurée sur GitHub : 846 px à 1920, 831 à 1280, 563 à 1012,
# 383 à 768 et 293 à 375. La version étroite s'applique donc jusqu'à 1011 px.
WIDE = 846
NARROW = 360
BREAKPOINT = 1011
MIN_FONT = 15
PAD_WIDE = 24
PAD_NARROW = 18
RADIUS = 12

# ------------------------------------------------------------------ langages
EXTENSIONS = {
    ".py": "Python", ".ipynb": "Jupyter Notebook", ".js": "JavaScript", ".mjs": "JavaScript",
    ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".html": "HTML", ".htm": "HTML",
    ".css": "CSS", ".r": "R", ".sql": "SQL", ".sh": "Shell", ".ps1": "PowerShell", ".bat": "Batchfile",
    ".java": "Java", ".c": "C", ".cpp": "C++", ".rs": "Rust", ".go": "Go", ".dax": "DAX",
}
FILENAMES = {"dockerfile": "Dockerfile"}
LANGUAGE_COLORS = {   # couleurs officielles (GitHub Linguist)
    "Python": "#3572A5", "Jupyter Notebook": "#DA5B0B", "JavaScript": "#F1E05A", "TypeScript": "#3178C6",
    "HTML": "#E34C26", "CSS": "#663399", "R": "#198CE7", "SQL": "#E38C00", "Shell": "#89E051",
    "PowerShell": "#012456", "Batchfile": "#C1F12E", "Dockerfile": "#384D54", "Java": "#B07219",
    "C": "#555555", "C++": "#F34B7D", "Rust": "#DEA584", "Go": "#00ADD8", "DAX": "#E38C00",
}
OTHER_COLOR = "#64748B"
# fichiers générés et dépendances tierces, exclus du calcul des langages
EXCLUDED_PATHS = (
    r"(^|/)(node_modules|vendor|third_party|dist|build|docs?|\.venv|venv|__pycache__)/",   # docs/ : règle GitHub
    r"\.min\.(js|css)$",
    r"(^|/)plotly[^/]*\.js$",
    r"(^|/)[^/]*visuali[sz]ation[^/]*/.*\.html?$",
)
EXCLUDED_REPOS = (LOGIN,)   # le code de cette page elle-même
TOP_LANGUAGES = 5

# -------------------------------------------------------------------- projets
# Faits vérifiés dans le code et les README des dépôts (décembre 2026).
PROJECTS = (
    {
        "slug": "budget", "repo": "BudgetDecisionSystem", "demo": "https://budget-decision-system.streamlit.app/",
        "name": {"en": "Budget Decision System", "fr": "Budget Decision System"},
        "problem": {"en": "Which projects should a limited budget fund?",
                    "fr": "Quels projets financer avec un budget limité ?"},
        "solution": {"en": "Exact sparse knapsack, a greedy baseline and a Pareto frontier over margin, "
                           "risk and cost, with a Monte Carlo search.",
                     "fr": "Sac à dos exact, référence gloutonne et front de Pareto marge, risque et coût, "
                           "avec recherche Monte Carlo."},
        "tech": "Python · Streamlit · Plotly · pytest",
        "algorithms": "Knapsack DP · Greedy · Pareto · Monte Carlo",
        "status": {"en": "Live demo", "fr": "Démo en ligne"},
    },
    {
        "slug": "mean-reversion", "repo": "projet9-retour-moyenne", "demo": "",
        "name": {"en": "Mean-Reversion Trading Study", "fr": "Étude de retour à la moyenne"},
        "problem": {"en": "Does a mean-reversion rule survive costs and out-of-sample testing?",
                    "fr": "Une règle de retour à la moyenne résiste-t-elle aux coûts et au hors échantillon ?"},
        "solution": {"en": "Backtest on five US ETFs with a chronological split, walk-forward, block bootstrap "
                           "and random-entry benchmarks.",
                     "fr": "Backtest sur cinq ETF américains : découpage chronologique, walk-forward, "
                           "bootstrap par blocs et entrées aléatoires."},
        "tech": "Python · pandas · Streamlit · Plotly · GitHub Actions",
        "algorithms": "z-score · Bollinger · ADF · Engle-Granger · walk-forward",
        "status": {"en": "Educational, not advice", "fr": "Pédagogique, pas un conseil"},
    },
    {
        "slug": "fx-treasury", "repo": "tanger-auto-parts-fx-treasury", "demo": "",
        "name": {"en": "FX Treasury & Hedging", "fr": "Trésorerie et couverture de change"},
        "problem": {"en": "How should an importer finance and hedge a USD payment?",
                    "fr": "Comment un importateur doit-il financer et couvrir un paiement en USD ?"},
        "solution": {"en": "Forward pricing, strategy comparison, Monte Carlo VaR and Expected Shortfall, "
                           "scenarios and explainable decision rules.",
                     "fr": "Cours à terme, comparaison de stratégies, VaR et Expected Shortfall Monte Carlo, "
                           "scénarios et règles de décision explicables."},
        "tech": "Python · Dash · SciPy · openpyxl · pytest",
        "algorithms": "Forward pricing · GBM Monte Carlo · VaR / ES",
        "status": {"en": "Coursework · team of 3", "fr": "Projet d'études · équipe de 3"},
    },
    {
        "slug": "paymaroc", "repo": "PAYMAROC", "demo": "https://moha-youssef-benchrif.github.io/PAYMAROC/",
        "name": {"en": "PayMaroc Risk Cockpit", "fr": "PayMaroc · Risk Cockpit"},
        "problem": {"en": "How should a fast-growing fintech (fictitious case) control its risks?",
                    "fr": "Comment une fintech en croissance (cas fictif) maîtrise-t-elle ses risques ?"},
        "solution": {"en": "Interactive site: 11 risks, likelihood-impact map, COSO 2013 gaps, RACI and "
                           "recommendations, all built from one data file.",
                     "fr": "Site interactif : 11 risques, carte probabilité-impact, lacunes COSO 2013, RACI et "
                           "recommandations, issus d'une seule source."},
        "tech": "HTML · CSS · JavaScript · SVG · Python",
        "algorithms": "P×I scoring · COSO 2013 · RACI",
        "status": {"en": "Live demo · team of 2", "fr": "Démo en ligne · équipe de 2"},
    },
)

# (dépôt, démo, description) : les autres projets, en tableau sous les cartes
OTHER_PROJECTS = (
    ("PMBOK-Investment-Control-System", "",
     {"en": "Investment project control: CP-SAT resource levelling, earned value, Monte Carlo (Dash, Excel)",
      "fr": "Pilotage de projet d'investissement : lissage CP-SAT, valeur acquise, Monte Carlo (Dash, Excel)"}),
    ("site-projet5", "",
     {"en": "Financing an industrial photovoltaic plant: cash flows, NPV, IRR, DSCR (coursework)",
      "fr": "Financement d'une centrale photovoltaïque industrielle : flux, VAN, TRI, DSCR (projet d'études)"}),
    ("site-assurance-vie-interactif", "https://moha-youssef-benchrif.github.io/site-assurance-vie-interactif/",
     {"en": "Life insurance decision cockpit: indicators, benchmark, Monte Carlo simulator",
      "fr": "Cockpit de décision assurance vie : indicateurs, benchmark, simulateur Monte Carlo"}),
    ("XAU-USD-APP", "",
     {"en": "Single-page gold (XAU/USD) dashboard: event calendar, risk rules, trade journal",
      "fr": "Tableau de bord or (XAU/USD) en une page : calendrier, règles de risque, journal"}),
    ("Rproject", "",
     {"en": "Bayesian statistics in R: Beta-Binomial, Metropolis-Hastings, Gibbs (in progress, code not yet published)",
      "fr": "Statistique bayésienne en R : Beta-Binomial, Metropolis-Hastings, Gibbs (en cours, code pas encore publié)"}),
)

# -------------------------------------------------------------------- stack
# Retrouvé dans le code public des dépôts.
TECH = (
    ({"en": "Programming", "fr": "Programmation"}, ("Python", "JavaScript", "HTML / CSS")),
    ({"en": "Data & visualisation", "fr": "Données et visualisation"},
     ("pandas", "NumPy", "SciPy", "Matplotlib", "Plotly", "Dash", "Streamlit")),
    ({"en": "Finance & optimisation", "fr": "Finance et optimisation"},
     ("Monte Carlo", "VaR / ES", "NPV / IRR", "Knapsack", "Pareto", "OR-Tools CP-SAT", "Walk-forward")),
    ({"en": "Engineering & reporting", "fr": "Ingénierie et restitution"},
     ("Git", "GitHub Actions", "pytest", "Excel (openpyxl)")),
)
# Déclaré sur le profil précédent, sans code public à ce jour.
TECH_ALSO = ("SQL", "R", "Power BI", "DAX", "Tableau", "Power Query", "scikit-learn")

# -------------------------------------------------------------------- textes
MONTHS = {
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
    "fr": ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."),
}
WEEKDAYS = {"en": ("Mon", "Wed", "Fri"), "fr": ("lun", "mer", "ven")}

T = {
    "en": {
        "role": "Financial Engineering Student",
        "focus": ("Quantitative Finance", "Data Science", "Software Engineering"),
        "motto": "From financial data to defensible decisions",
        "education": "Financial Engineering, EMSI Tanger (5th year)",
        "location": "Tangier, Morocco",
        "interests": ("Quantitative Finance", "Artificial Intelligence", "Mathematical Optimization", "Data Science"),
        "status": ("Building financial & intelligent systems", "Open to opportunities"),
        "contributions": "contributions", "days": "days", "day": "day",
        "last30": "Last 30 days", "longest": "Longest streak", "last12": "Last 12 months",
        "active_days": "Active days", "best_day": "Best day", "per_active": "Per active day",
        "best_month": "Best month", "active_rate": "activity rate", "of_days": "of {n} days",
        "vs_prev": "{delta} vs previous 30 days", "average_of": "over {n} active days",
        "less": "Less", "more": "More", "no_data": "No contributions in this period",
        "monthly": "Monthly contributions", "avg_month": "average {v} per month",
        "stats": "GitHub statistics", "stars": "Stars earned", "commits": "Commits, 12 months",
        "prs": "Pull requests", "issues": "Issues", "repos": "Public repositories",
        "contributed": "Contributed to", "followers": "Followers",
        "stats_note": "Public data · stars exclude forks", "stats_note2": "PRs and issues: all time",
        "languages": "Code by language", "other": "Other",
        "lang_note": "Share of source bytes, public repos.", "lang_note2": "Forks and generated files excluded. Not a skill level.",
        "repo_count": "{n} repos", "repo_one": "1 repo",
        "total": "Total contributions", "current": "Current streak", "since": "since {d}",
        "no_streak": "No active streak", "last_active": "Last active {d}", "none_yet": "No activity yet",
        "stack": "Tech stack", "also": "Also in my toolkit", "as_of": "as of {d}",
        "problem": "Problem", "solution": "Solution", "algorithms": "Methods", "tools": "Stack",
        "per_day_unit": "contributions", "total_since": "since {d}", "commits_12": "commits", "best_marker": "Best day: {n} on {d}",
        "other_days": "other", "commits_word": "commits", "pr_word": "pull requests",
        "repos_word": "new repositories", "other_word": "other",
        "methodology": "Method",
        "steps": (("Need", "scoping, KPIs"), ("Data", "cleaning, ETL"), ("Analysis", "stats, models"),
                  ("Visual", "dashboards"), ("Decision", "KPI follow-up")),
        "updated": "updated {d}",
    },
    "fr": {
        "role": "Élève ingénieur en Ingénierie Financière",
        "focus": ("Finance quantitative", "Data Science", "Génie logiciel"),
        "motto": "Des données financières aux décisions défendables",
        "education": "Ingénierie Financière, EMSI Tanger (5e année)",
        "location": "Tanger, Maroc",
        "interests": ("Finance quantitative", "Intelligence artificielle", "Optimisation mathématique", "Data Science"),
        "status": ("Construit des systèmes financiers et intelligents", "Ouvert aux opportunités"),
        "contributions": "contributions", "days": "jours", "day": "jour",
        "last30": "30 derniers jours", "longest": "Plus longue série", "last12": "12 derniers mois",
        "active_days": "Jours actifs", "best_day": "Meilleure journée", "per_active": "Par jour actif",
        "best_month": "Meilleur mois", "active_rate": "d'activité", "of_days": "sur {n} jours",
        "vs_prev": "{delta} vs 30 j. avant", "average_of": "sur {n} jours actifs",
        "less": "Moins", "more": "Plus", "no_data": "Aucune contribution sur la période",
        "monthly": "Contributions mensuelles", "avg_month": "moyenne {v} par mois",
        "stats": "Statistiques GitHub", "stars": "Étoiles reçues", "commits": "Commits, 12 mois",
        "prs": "Pull requests", "issues": "Issues", "repos": "Dépôts publics",
        "contributed": "Contributions à d'autres", "followers": "Abonnés",
        "stats_note": "Public · étoiles hors forks", "stats_note2": "PR et issues : depuis l'origine",
        "languages": "Code par langage", "other": "Autres",
        "lang_note": "Part des octets de code, dépôts publics.",
        "lang_note2": "Hors forks et fichiers générés. Pas un niveau de maîtrise.",
        "repo_count": "{n} dépôts", "repo_one": "1 dépôt",
        "total": "Contributions totales", "current": "Série actuelle", "since": "depuis le {d}",
        "no_streak": "Pas de série en cours", "last_active": "Actif le {d}",
        "none_yet": "Pas encore d'activité",
        "stack": "Technologies", "also": "Également pratiqués", "as_of": "au {d}",
        "problem": "Problème", "solution": "Solution", "algorithms": "Méthodes", "tools": "Outils",
        "per_day_unit": "contributions", "total_since": "depuis le {d}", "commits_12": "commits", "best_marker": "Record : {n} le {d}",
        "other_days": "autres", "commits_word": "commits", "pr_word": "pull requests",
        "repos_word": "nouveaux dépôts", "other_word": "autres",
        "methodology": "Méthode",
        "steps": (("Besoin", "cadrage, KPI"), ("Données", "nettoyage, ETL"), ("Analyse", "stats, modèles"),
                  ("Visuel", "dashboards"), ("Décision", "suivi des KPI")),
        "updated": "mis à jour le {d}",
    },
}
