#!/usr/bin/env python3
"""gitdash CLI entry point."""

from __future__ import annotations

import argparse
import json
import sys

from rich.console import Console

from .api import get_client
from .dashboard import render_compare, render_dashboard


def parse_repo(s: str) -> tuple[str, str]:
    parts = s.strip().split("/")
    if len(parts) != 2 or not all(parts):
        raise SystemExit(f"❌  Invalid repo format: '{s}'. Expected 'owner/repo'.")
    return parts[0], parts[1]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="gitdash",
        description="📊 Beautiful GitHub repo analytics in your terminal",
    )
    parser.add_argument("repo", help="GitHub repository in owner/repo format")
    parser.add_argument(
        "--compare",
        metavar="OWNER/REPO2",
        help="Compare with another repository",
    )
    parser.add_argument(
        "--export",
        metavar="FILE",
        help="Export stats to a JSON file",
    )

    args = parser.parse_args(argv)

    console = Console()
    owner, repo = parse_repo(args.repo)

    with get_client() as client:
        data = render_dashboard(console, client, owner, repo)

        if args.compare:
            render_compare(console, client, args.repo, args.compare)

    if args.export:
        with open(args.export, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        console.print(f"[bold green]✅ Stats exported to {args.export}[/bold green]")


if __name__ == "__main__":
    main()
