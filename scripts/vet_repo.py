#!/usr/bin/env python3
"""Deterministic GitHub repository vetting helper for githubify.

Uses Python standard library only. Queries GitHub REST API for repository
health, license, activity recency, and basic hygiene signals.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any


GITHUB_REPO_RE = re.compile(r"^(?:https?://github\.com/)?([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git|/.*)?$")


def parse_repo_slug(raw: str) -> str:
    """Normalize a GitHub URL or owner/repo string into 'owner/repo'."""
    match = GITHUB_REPO_RE.match(raw.strip())
    if not match:
        raise ValueError(f"Invalid GitHub repo identifier: {raw!r}")
    return match.group(1)


def github_get(url: str, token: str | None) -> Any:
    """Perform a GET request against the GitHub REST API."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "githubify-vet-repo/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def vet_repository(slug: str, token: str | None) -> dict[str, Any]:
    """Fetch metadata and compute deterministic vetting signals for a repo."""
    repo = github_get(f"https://api.github.com/repos/{slug}", token)
    pushed_at = repo.get("pushed_at")
    days_since_push: int | None = None
    if pushed_at:
        pushed_dt = dt.datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
        days_since_push = (dt.datetime.now(dt.timezone.utc) - pushed_dt).days

    # Check root contents for tests, CI workflows, and SECURITY.md
    has_tests = False
    has_ci = False
    has_security_md = False
    try:
        contents = github_get(f"https://api.github.com/repos/{slug}/contents", token)
        if isinstance(contents, list):
            names = {item.get("name", "").lower() for item in contents}
            has_tests = any(n in names for n in ("tests", "test", "__tests__", "spec"))
            has_security_md = "security.md" in names
            if ".github" in names:
                gh_dir = github_get(f"https://api.github.com/repos/{slug}/contents/.github", token)
                if isinstance(gh_dir, list):
                    gh_names = {item.get("name", "").lower() for item in gh_dir}
                    has_ci = "workflows" in gh_names
                    has_security_md = has_security_md or ("security.md" in gh_names)
    except urllib.error.HTTPError:
        pass

    archived = bool(repo.get("archived"))
    if archived:
        status = "ARCHIVED"
    elif days_since_push is not None and days_since_push > 730:
        status = "STALE"
    elif days_since_push is not None and days_since_push <= 365:
        status = "ACTIVE"
    else:
        status = "SLOW"

    license_info = repo.get("license") or {}
    return {
        "repo": repo.get("full_name", slug),
        "url": repo.get("html_url", f"https://github.com/{slug}"),
        "status": status,
        "archived": archived,
        "fork": bool(repo.get("fork")),
        "stars": repo.get("stargazers_count", 0),
        "forks": repo.get("forks_count", 0),
        "open_issues": repo.get("open_issues_count", 0),
        "language": repo.get("language"),
        "license": license_info.get("spdx_id") or "NONE",
        "pushed_at": pushed_at,
        "days_since_push": days_since_push,
        "has_tests_dir": has_tests,
        "has_ci_workflows": has_ci,
        "has_security_md": has_security_md,
        "topics": repo.get("topics", []),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Vet GitHub repositories via REST API.")
    parser.add_argument("repos", nargs="+", help="GitHub repo slugs (owner/repo) or URLs")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    results: list[dict[str, Any]] = []

    for raw in args.repos:
        try:
            slug = parse_repo_slug(raw)
            results.append(vet_repository(slug, token))
        except (ValueError, urllib.error.HTTPError, urllib.error.URLError) as exc:
            results.append({"repo": raw, "error": str(exc)})

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            if "error" in item:
                print(f"[ERROR] {item['repo']}: {item['error']}")
                continue
            print(
                f"{item['repo']} | {item['status']} | stars={item['stars']} | "
                f"pushed={item['days_since_push']}d ago | license={item['license']} | "
                f"tests={item['has_tests_dir']} | ci={item['has_ci_workflows']} | "
                f"security_md={item['has_security_md']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
