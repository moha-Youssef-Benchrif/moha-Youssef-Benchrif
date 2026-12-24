"""Collecte : filtrage public, fusion des années, échec sans résultat partiel."""

import base64
import io
import json
import sys
import unittest
import urllib.error
from unittest import mock
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import github_api  # noqa: E402

LOGIN = "moha-Youssef-Benchrif"


def repo(name, fork=False, stars=0, branch="main"):
    return {"name": name, "isFork": fork, "stargazerCount": stars,
            "defaultBranchRef": {"name": branch} if branch else None}


def calendar(days):
    return {"weeks": [{"contributionDays": [{"date": d, "contributionCount": n} for d, n in days.items()]}]}


class Fake:
    def __init__(self, repos, trees, years, truncated=()):
        self.repos, self.trees, self.years, self.truncated = repos, trees, years, truncated
        self.tree_calls = []

    def gql(self, query, variables):
        if "createdAt" in query:
            return {"user": {"createdAt": "2025-10-01T09:00:00Z", "followers": {"totalCount": 21},
                             "repositories": {"totalCount": len(self.repos), "nodes": self.repos,
                                              "pageInfo": {"hasNextPage": False}},
                             "repositoriesContributedTo": {"totalCount": 0}},
                    "prs": {"issueCount": 3}, "issues": {"issueCount": 0}}
        if "contributionCalendar" in query:
            year = int(variables["from"][:4])
            return {"user": {"contributionsCollection": {"contributionCalendar": calendar(self.years.get(year, {}))}}}
        return {"user": {"contributionsCollection": {
            "totalCommitContributions": 132, "totalPullRequestContributions": 3, "totalIssueContributions": 0,
            "totalPullRequestReviewContributions": 0, "totalRepositoryContributions": 13,
            "contributionCalendar": {"totalContributions": 148}}}}

    def rest(self, path):
        name = path.split("/")[2]
        if "/git/blobs/" in path:
            notebook = {"cells": [{"cell_type": "code", "source": ["x = 1\n", "y = 2\n"], "outputs": ["z" * 500]},
                                  {"cell_type": "markdown", "source": ["# titre"]}]}
            return {"encoding": "base64", "content": base64.b64encode(json.dumps(notebook).encode()).decode()}
        self.tree_calls.append(name)
        return {"truncated": name in self.truncated,
                "tree": [{"type": "blob", "path": p, "size": s, "sha": p} for p, s in self.trees.get(name, {}).items()]}


class Snapshot(unittest.TestCase):
    def fake(self, **kwargs):
        return Fake(
            repos=[repo("a", stars=2), repo("b"), repo("forked", fork=True, stars=50),
                   repo(LOGIN), repo("empty", branch=None)],
            trees={"a": {"x.py": 100, "docs/index.html": 900}, "b": {"y.py": 50, "z.js": 30},
                   "forked": {"f.c": 999}, LOGIN: {"main.py": 999}},
            years={2025: {"2025-10-01": 1, "2025-10-02": 0}, 2026: {"2026-12-23": 5, "2026-12-24": 0}},
            **kwargs)

    def snapshot(self, fake):
        return github_api.build_snapshot(fake.gql, fake.rest, LOGIN, date(2026, 12, 24))

    def test_merges_years_and_keeps_only_active_days(self):
        s = self.snapshot(self.fake())
        self.assertEqual(s["as_of"], "2026-12-24")
        self.assertEqual(s["days"], {"2025-10-01": 1, "2026-12-23": 5})

    def test_languages_skip_forks_profile_repo_and_generated_files(self):
        fake = self.fake()
        s = self.snapshot(fake)
        self.assertEqual(s["languages"], {"Python": 150, "JavaScript": 30})
        self.assertEqual(s["repos"], {"Python": 2, "JavaScript": 1})
        self.assertEqual(sorted(fake.tree_calls), ["a", "b"])

    def test_notebooks_count_code_cells_only(self):
        fake = self.fake()
        fake.trees["b"] = {"n.ipynb": 900_000}
        self.assertEqual(self.snapshot(fake)["languages"]["Jupyter Notebook"], 12)

    def test_profile_numbers(self):
        s = self.snapshot(self.fake())
        self.assertEqual(s["profile"], {"stars": 2, "followers": 21, "public_repos": 5,
                                        "contributed_to": 0, "pull_requests": 3, "issues": 0})
        self.assertEqual(s["window_totals"]["commits"], 132)
        self.assertEqual(s["window_totals"]["repositories"], 13)

    def test_truncated_tree_fails_instead_of_undercounting(self):
        with self.assertRaises(github_api.ApiError):
            self.snapshot(self.fake(truncated=("b",)))

    def test_graphql_errors_fail(self):
        with self.assertRaises(github_api.ApiError):
            github_api.unwrap({"data": {"user": None}, "errors": [{"message": "rate limited"}]})


class Http(unittest.TestCase):
    """Chemin utilisé dans GitHub Actions (le réseau est simulé)."""

    def error(self, code):
        return urllib.error.HTTPError("https://api.github.com/x", code, "erreur", {}, None)

    def call(self, *responses):
        with mock.patch("urllib.request.urlopen", side_effect=list(responses)) as urlopen, \
                mock.patch("time.sleep"):
            return github_api._http("https://api.github.com/x", "jeton-secret"), urlopen.call_count

    def test_retries_a_server_error_then_succeeds(self):
        self.assertEqual(self.call(self.error(502), io.BytesIO(b'{"ok": 1}')), ({"ok": 1}, 2))

    def test_gives_up_after_three_attempts(self):
        with self.assertRaises(github_api.ApiError):
            self.call(*[self.error(503)] * 3)

    def test_a_refused_token_fails_at_once_without_leaking_it(self):
        with self.assertRaises(github_api.ApiError) as caught:
            self.call(self.error(401))
        self.assertNotIn("jeton-secret", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
