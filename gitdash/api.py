"""GitHub API client with optional token authentication."""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

GITHUB_API = "https://api.github.com"


def _get_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get(client: httpx.Client, url: str, params: dict | None = None) -> Any:
    r = client.get(url, params=params)
    if r.status_code == 403:
        raise SystemExit("❌  GitHub API rate limit hit. Set GITHUB_TOKEN env var.")
    if r.status_code == 404:
        raise SystemExit(f"❌  Not found: {url}")
    r.raise_for_status()
    return r.json()


def fetch_repo_info(client: httpx.Client, owner: str, repo: str) -> dict:
    """Fetch basic repo information."""
    return _get(client, f"{GITHUB_API}/repos/{owner}/{repo}")


def fetch_contributors(client: httpx.Client, owner: str, repo: str) -> list[dict]:
    return _get(client, f"{GITHUB_API}/repos/{owner}/{repo}/contributors", {"per_page": 20})


def fetch_languages(client: httpx.Client, owner: str, repo: str) -> dict[str, int]:
    return _get(client, f"{GITHUB_API}/repos/{owner}/{repo}/languages")


def fetch_recent_commits(client: httpx.Client, owner: str, repo: str, count: int = 10) -> list[dict]:
    return _get(client, f"{GITHUB_API}/repos/{owner}/{repo}/commits", {"per_page": count})


def fetch_releases(client: httpx.Client, owner: str, repo: str) -> list[dict]:
    return _get(client, f"{GITHUB_API}/repos/{owner}/{repo}/releases", {"per_page": 10})


def fetch_commit_activity(client: httpx.Client, owner: str, repo: str) -> list[dict]:
    """Fetch weekly commit activity for the last year."""
    return _get(client, f"{GITHUB_API}/repos/{owner}/{repo}/stats/commit_activity")


def fetch_star_history(client: httpx.Client, owner: str, repo: str) -> list[dict]:
    """Fetch stargazers with timestamps for trend analysis."""
    data: list[dict] = []
    page = 1
    while True:
        batch = _get(
            client,
            f"{GITHUB_API}/repos/{owner}/{repo}/stargazers",
            {"per_page": 100, "page": page},
        )
        if not batch:
            break
        data.extend(batch)
        if len(batch) < 100:
            break
        page += 1
        # cap at 1000 to avoid excessive API calls
        if len(data) >= 1000:
            break
    return data


def get_client() -> httpx.Client:
    return httpx.Client(headers=_get_headers(), timeout=30)
