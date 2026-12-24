"""Collecte des données publiques du profil via l'API GitHub.

Dans GitHub Actions : jeton éphémère GITHUB_TOKEN. En local : la CLI `gh`
déjà connectée, qui garde le jeton pour elle. Aucun jeton n'est écrit ni affiché.
"""

import base64
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

import config
import metrics


class ApiError(RuntimeError):
    pass


PROFILE_QUERY = """
query($login: String!, $prs: String!, $issues: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      pageInfo { hasNextPage }
      nodes { name isFork stargazerCount defaultBranchRef { name } }
    }
    repositoriesContributedTo(privacy: PUBLIC, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST]) { totalCount }
  }
  prs: search(type: ISSUE, query: $prs) { issueCount }
  issues: search(type: ISSUE, query: $issues) { issueCount }
}
"""

CALENDAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""

TOTALS_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      totalPullRequestReviewContributions totalRepositoryContributions
    }
  }
}
"""


def unwrap(payload):
    if payload.get("errors") or not payload.get("data"):
        messages = "; ".join(e.get("message", "?") for e in payload.get("errors", [])) or "réponse vide"
        raise ApiError(f"GraphQL : {messages}")
    return payload["data"]


def _http(url, token, body=None, attempts=3):
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
               "User-Agent": "profile-readme-generator"}
    data = json.dumps(body).encode() if body else None
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in (403, 429, 500, 502, 503, 504) or attempt == attempts:
                raise ApiError(f"HTTP {error.code} sur {url}") from None
            wait = int(error.headers.get("Retry-After") or 0) or 5 * attempt
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt == attempts:
                raise ApiError(f"réseau : {error} sur {url}") from None
            wait = 5 * attempt
        time.sleep(min(wait, 60))


def _gh(args, stdin=None):
    try:
        done = subprocess.run(["gh", "api", *args], input=stdin, capture_output=True, text=True,
                              encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ApiError(f"gh : {error}") from None
    if done.returncode:
        raise ApiError(f"gh api : {done.stderr.strip()[:300]}")
    return json.loads(done.stdout)


def transport():
    """(gql, rest) selon l'environnement."""
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return (lambda q, v: unwrap(_http("https://api.github.com/graphql", token, {"query": q, "variables": v})),
                lambda path: _http(f"https://api.github.com/{path}", token))
    return (lambda q, v: unwrap(_gh(["graphql", "--input", "-"], json.dumps({"query": q, "variables": v}))),
            lambda path: _gh([path]))


def code_cells_size(blob):
    """Octets de code d'un notebook : les sorties (images, tableaux) ne comptent pas."""
    try:
        cells = json.loads(base64.b64decode(blob["content"]))["cells"]
        return sum(len("".join(c["source"]).encode()) for c in cells if c["cell_type"] == "code")
    except (ValueError, KeyError, TypeError) as error:
        raise ApiError(f"notebook illisible : {error}") from None


def build_snapshot(gql, rest, login, today):
    profile = gql(PROFILE_QUERY, {"login": login, "prs": f"author:{login} type:pr is:public",
                                  "issues": f"author:{login} type:issue is:public"})
    user = profile["user"]
    repos = user["repositories"]
    if repos["pageInfo"]["hasNextPage"]:
        raise ApiError("plus de 100 dépôts : ajouter la pagination")

    days = {}
    end_of_today = f"{today.isoformat()}T23:59:59Z"
    for year in range(int(user["createdAt"][:4]), today.year + 1):
        variables = {"login": login, "from": f"{year}-01-01T00:00:00Z",
                     "to": end_of_today if year == today.year else f"{year}-12-31T23:59:59Z"}
        calendar = gql(CALENDAR_QUERY, variables)["user"]["contributionsCollection"]["contributionCalendar"]
        for week in calendar["weeks"]:
            for item in week["contributionDays"]:
                if item["contributionCount"] and item["date"] <= today.isoformat():
                    days[item["date"]] = item["contributionCount"]

    totals = gql(TOTALS_QUERY, {"login": login, "from": f"{metrics.window_start(today)}T00:00:00Z",
                                "to": end_of_today})["user"]["contributionsCollection"]

    sizes, counts = {}, {}
    own = [r for r in repos["nodes"] if not r["isFork"]]
    for repository in own:
        branch = repository["defaultBranchRef"]
        if not branch or repository["name"] in config.EXCLUDED_REPOS:
            continue
        tree = rest(f"repos/{login}/{repository['name']}/git/trees/{branch['name']}?recursive=1")
        if tree.get("truncated"):
            raise ApiError(f"arbre tronqué pour {repository['name']}")
        used = set()
        for entry in tree["tree"]:
            language = entry["type"] == "blob" and metrics.classify(entry["path"])
            if language:
                size = entry.get("size", 0)
                if language == "Jupyter Notebook":
                    size = code_cells_size(rest(f"repos/{login}/{repository['name']}/git/blobs/{entry['sha']}"))
                sizes[language] = sizes.get(language, 0) + size
                used.add(language)
        for language in used:
            counts[language] = counts.get(language, 0) + 1

    return {
        "as_of": today.isoformat(),
        "days": dict(sorted(days.items())),
        "window_totals": {
            "commits": totals["totalCommitContributions"],
            "pull_requests": totals["totalPullRequestContributions"],
            "issues": totals["totalIssueContributions"],
            "reviews": totals["totalPullRequestReviewContributions"],
            "repositories": totals["totalRepositoryContributions"],
        },
        "profile": {
            "stars": sum(r["stargazerCount"] for r in own),
            "followers": user["followers"]["totalCount"],
            "public_repos": repos["totalCount"],
            "contributed_to": user["repositoriesContributedTo"]["totalCount"],
            "pull_requests": profile["prs"]["issueCount"],
            "issues": profile["issues"]["issueCount"],
        },
        "languages": sizes,
        "repos": counts,
    }
