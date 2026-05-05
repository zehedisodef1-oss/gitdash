"""Rich terminal dashboard rendering."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from rich.align import Align
from rich.bar import Bar
from rich.columns import Columns
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.layout import Layout
from rich.rule import Rule

from .api import (
    fetch_commit_activity,
    fetch_contributors,
    fetch_languages,
    fetch_recent_commits,
    fetch_releases,
    fetch_repo_info,
    fetch_star_history,
)


def _bar_chart(data: dict[str, int], width: int = 30) -> str:
    """Build a simple horizontal bar chart as text."""
    if not data:
        return "  (no data)"
    max_val = max(data.values())
    lines = []
    for label, val in data.items():
        bar_len = int((val / max_val) * width) if max_val else 0
        bar = "█" * bar_len
        lines.append(f"  {label:<18} {bar} {val:,}")
    return "\n".join(lines)


def render_dashboard(console: Console, client: Any, owner: str, repo: str) -> dict:
    """Render the full dashboard and return raw data for export."""

    # Fetch everything
    info = fetch_repo_info(client, owner, repo)
    contributors = fetch_contributors(client, owner, repo)
    languages = fetch_languages(client, owner, repo)
    commits = fetch_recent_commits(client, owner, repo)
    releases = fetch_releases(client, owner, repo)
    activity = fetch_commit_activity(client, owner, repo)
    stars = fetch_star_history(client, owner, repo)

    # ── Header ──────────────────────────────────────────────
    console.print()
    console.rule(f"[bold cyan]📊  {owner}/{repo}[/bold cyan]", style="cyan")
    console.print()

    # ── Overview row ────────────────────────────────────────
    overview = Table(show_header=False, box=None, expand=True)
    overview.add_column("k", style="bold yellow", width=18)
    overview.add_column("v")
    overview.add_row("⭐  Stars", f"{info.get('stargazers_count', 0):,}")
    overview.add_row("🍴  Forks", f"{info.get('forks_count', 0):,}")
    overview.add_row("🐛  Open Issues", f"{info.get('open_issues_count', 0):,}")
    overview.add_row("👀  Watchers", f"{info.get('subscribers_count', info.get('watchers_count', 0)):,}")
    overview.add_row("📐  License", (info.get("license") or {}).get("spdx_id", "N/A"))
    overview.add_row("🏷️  Default Branch", info.get("default_branch", "N/A"))
    overview.add_row("📅  Created", info.get("created_at", "N/A")[:10])
    overview.add_row("🔄  Last Push", (info.get("pushed_at") or "N/A")[:10])
    console.print(Panel(overview, title="Overview", border_style="cyan"))

    # ── Star trend (last 30 days) ──────────────────────────
    if stars:
        now = datetime.now(timezone.utc)
        cutoff_30 = now - timedelta(days=30)
        cutoff_7 = now - timedelta(days=7)
        stars_30 = sum(1 for s in stars if _parse_dt(s.get("starred_at", "")) >= cutoff_30)
        stars_7 = sum(1 for s in stars if _parse_dt(s.get("starred_at", "")) >= cutoff_7)
        console.print(Panel(
            f"  Last 7 days:  [bold green]+{stars_7}[/bold green] stars\n"
            f"  Last 30 days: [bold green]+{stars_30}[/bold green] stars\n"
            f"  Total:        {len(stars):,}",
            title="⭐ Star Trend", border_style="yellow"
        ))
    else:
        console.print(Panel("  (no star data)", title="⭐ Star Trend", border_style="yellow"))

    # ── Language breakdown ──────────────────────────────────
    if languages:
        total_bytes = sum(languages.values())
        lang_pct = {k: v for k, v in sorted(languages.items(), key=lambda x: -x[1])}
        chart = _bar_chart(lang_pct)
        console.print(Panel(chart, title="📊 Languages", border_style="green"))
    else:
        console.print(Panel("  (no language data)", title="📊 Languages", border_style="green"))

    # ── Commit frequency (last 30 days from activity) ──────
    if activity:
        # activity is weekly buckets; show last ~4 weeks
        recent = activity[-4:] if len(activity) >= 4 else activity
        total_commits = sum(d.get("total", 0) for d in recent)
        daily_all = [day for week in recent for day in week.get("days", [])]
        avg_day = sum(daily_all) / len(daily_all) if daily_all else 0
        console.print(Panel(
            f"  Last 4 weeks: [bold]{total_commits}[/bold] commits\n"
            f"  Avg/day:      [bold]{avg_day:.1f}[/bold]",
            title="📈 Commit Frequency", border_style="magenta"
        ))

    # ── Recent commits ─────────────────────────────────────
    if commits:
        ct = Table(title="📝 Recent Commits", show_lines=False)
        ct.add_column("Date", style="dim", width=12)
        ct.add_column("Author", style="cyan", width=18)
        ct.add_column("Message", style="white", max_width=60)
        for c in commits[:10]:
            commit = c.get("commit", {})
            date = commit.get("author", {}).get("date", "")[:10]
            author = commit.get("author", {}).get("name", "N/A")[:18]
            msg = commit.get("message", "").split("\n")[0][:60]
            ct.add_row(date, author, msg)
        console.print(ct)
    else:
        console.print(Panel("  (no commits)", title="📝 Recent Commits"))

    # ── Top contributors ───────────────────────────────────
    if contributors:
        ctable = Table(title="👥 Top Contributors", show_lines=False)
        ctable.add_column("#", style="dim", width=4)
        ctable.add_column("User", style="cyan", width=20)
        ctable.add_column("Contributions", style="bold green")
        for i, c in enumerate(contributors[:15], 1):
            ctable.add_row(str(i), c.get("login", "N/A"), f"{c.get('contributions', 0):,}")
        console.print(ctable)

    # ── Releases ────────────────────────────────────────────
    if releases:
        rtable = Table(title="📦 Releases", show_lines=False)
        rtable.add_column("Tag", style="bold yellow", width=18)
        rtable.add_column("Name", style="white", max_width=30)
        rtable.add_column("Published", style="dim", width=12)
        for r in releases[:5]:
            rtable.add_row(
                r.get("tag_name", "N/A"),
                (r.get("name") or "N/A")[:30],
                (r.get("published_at") or "N/A")[:10],
            )
        console.print(rtable)

    console.print()
    console.rule(style="dim")
    console.print()

    # Return raw data for JSON export
    return {
        "repo": f"{owner}/{repo}",
        "info": {
            "stars": info.get("stargazers_count"),
            "forks": info.get("forks_count"),
            "open_issues": info.get("open_issues_count"),
            "license": (info.get("license") or {}).get("spdx_id"),
            "languages": languages,
            "description": info.get("description"),
        },
        "top_contributors": [
            {"login": c.get("login"), "contributions": c.get("contributions")}
            for c in (contributors or [])[:15]
        ],
        "recent_commits": [
            {
                "sha": c.get("sha", "")[:7],
                "message": c.get("commit", {}).get("message", "").split("\n")[0],
                "author": c.get("commit", {}).get("author", {}).get("name"),
                "date": c.get("commit", {}).get("author", {}).get("date"),
            }
            for c in (commits or [])[:10]
        ],
        "releases": [
            {"tag": r.get("tag_name"), "name": r.get("name"), "date": r.get("published_at")}
            for r in (releases or [])[:5]
        ],
    }


def render_compare(console: Console, client: Any, repo1: str, repo2: str) -> None:
    """Render a side-by-side comparison of two repos."""

    info1 = fetch_repo_info(client, *repo1.split("/"))
    info2 = fetch_repo_info(client, *repo2.split("/"))
    langs1 = fetch_languages(client, *repo1.split("/"))
    langs2 = fetch_languages(client, *repo2.split("/"))

    console.print()
    console.rule(f"[bold cyan]⚔️  {repo1} vs {repo2}[/bold cyan]", style="cyan")
    console.print()

    table = Table(show_header=True)
    table.add_column("Metric", style="bold yellow")
    table.add_column(repo1, style="cyan", justify="right")
    table.add_column(repo2, style="green", justify="right")
    table.add_column("Winner", justify="center")

    metrics = [
        ("⭐ Stars", "stargazers_count"),
        ("🍴 Forks", "forks_count"),
        ("🐛 Open Issues", "open_issues_count"),
        ("👀 Watchers", "subscribers_count"),
        ("📏 Size (KB)", "size"),
    ]

    for label, key in metrics:
        v1 = info1.get(key, 0) or 0
        v2 = info2.get(key, 0) or 0
        winner = "🟡" if v1 > v2 else ("🟢" if v2 > v1 else "🤝")
        table.add_row(label, f"{v1:,}", f"{v2:,}", winner)

    # Language comparison
    l1 = sorted(langs1.items(), key=lambda x: -x[1])
    l2 = sorted(langs2.items(), key=lambda x: -x[1])
    table.add_row(
        "📊 Top Language",
        l1[0][0] if l1 else "N/A",
        l2[0][0] if l2 else "N/A",
        "—",
    )

    console.print(table)
    console.print()


def _parse_dt(s: str) -> datetime:
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return datetime(2000, 1, 1, tzinfo=timezone.utc)
