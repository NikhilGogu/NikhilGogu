"""Reads what the live figures show from the GitHub API."""
from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone

LOGIN = "NikhilGogu"
UPSTREAM = "puranikyashaswin/ferrotensor"

QUERY = """
query($login: String!, $merged: String!, $upstream: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
  merged: search(query: $merged, type: ISSUE) { issueCount }
  upstream: search(query: $upstream, type: ISSUE, first: 100) {
    issueCount
    nodes { ... on PullRequest { number title mergedAt } }
  }
}
"""


def fetch() -> dict:
    """The contribution calendar, the count of merged pull requests and the ones merged upstream."""
    variables = {
        "login": LOGIN,
        "merged": f"author:{LOGIN} is:pr is:merged is:public",
        "upstream": f"repo:{UPSTREAM} author:{LOGIN} is:pr is:merged",
    }
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-figures"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise SystemExit(f"GitHub API: {payload['errors']}")
    data = payload["data"]
    weeks = [
        [{"date": d["date"], "count": d["contributionCount"], "weekday": d["weekday"]} for d in week["contributionDays"]]
        for week in data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    ]
    # An empty calendar is an API fault, and drawing it would publish a blank year.
    if not any(d["count"] for week in weeks for d in week):
        raise SystemExit("GitHub API returned no contributions")
    merged = sorted((p for p in data["upstream"]["nodes"] if p), key=lambda p: p["mergedAt"], reverse=True)
    today = datetime.now(timezone.utc)
    return {
        "weeks": weeks,
        "merged_prs": data["merged"]["issueCount"],
        "upstream_prs": [{"number": p["number"], "title": p["title"], "merged": p["mergedAt"][:10]} for p in merged],
        "upstream_total": data["upstream"]["issueCount"],
        "updated": f"{today.day} {today:%b %Y}",
    }
