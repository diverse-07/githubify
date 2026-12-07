#!/usr/bin/env python3
"""Deterministic GitHub repository discovery and vetting helper for githubify.

Zero external dependencies (Python standard library only). Supports both:
  1. Repository search via GitHub REST /search/repositories (--search)
  2. Multi-signal vetting (CHAOSS bus-factor proxy, releases, build-hook surface,
     optional OpenSSF Scorecard lookup) for one or more owner/repo slugs or URLs.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

GITHUB_REPO_RE = re.compile(
    r"^(?:https?://github\.com/)?([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git|/.*)?$"
)
CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\ufeff]")
RISKY_MANIFESTS = {
    "setup.py",
    "build.rs",
    "cmakelists.txt",
    "makefile",
    "dockerfile",
    ".vscode",
    ".husky",
    "package.json",
    "pyproject.toml",
}


def sanitize_text(value: str | None, max_len: int = 200) -> str:
    """Strip control/zero-width characters and truncate untrusted repo text."""
    if not value:
        return ""
    cleaned = CONTROL_CHARS_RE.sub("", value).strip()
    return cleaned[:max_len] + ("..." if len(cleaned) > max_len else "")


def parse_repo_slug(raw: str) -> str:
    """Normalize a GitHub URL or owner/repo string into 'owner/repo'."""
    match = GITHUB_REPO_RE.match(raw.strip())
    if not match:
        raise ValueError(f"Invalid GitHub repo identifier: {raw!r}")
    return match.group(1)


def http_get_json(url: str, token: str | None = None, github: bool = True) -> Any:
    """Fetch JSON from an HTTPS URL with clean rate-limit error reporting."""
    headers = {"User-Agent": "githubify-vet-repo/3.0"}
    if github:
        headers["Accept"] = "application/vnd.github+json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        remaining = exc.headers.get("x-ratelimit-remaining") if exc.headers else None
        reset = exc.headers.get("x-ratelimit-reset") if exc.headers else None
        if exc.code in (403, 429) and remaining == "0":
            reset_iso = (
                dt.datetime.fromtimestamp(int(reset), tz=dt.timezone.utc).isoformat()
                if reset and reset.isdigit()
                else "unknown"
            )
            raise RuntimeError(
                f"GitHub API rate limit exceeded (HTTP {exc.code}; resets at {reset_iso}). "
                "Set GITHUB_TOKEN or fall back to web search."
            ) from exc
        raise


def search_repositories(query: str, limit: int, token: str | None) -> list[dict[str, Any]]:
    """Search public GitHub repositories via REST API."""
    params = urllib.parse.urlencode({"q": query, "sort": "stars", "order": "desc", "per_page": limit})
    data = http_get_json(f"https://api.github.com/search/repositories?{params}", token=token)
    out: list[dict[str, Any]] = []
    for item in data.get("items", [])[:limit]:
        lic = item.get("license") or {}
        out.append({
            "repo": item.get("full_name"),
            "url": item.get("html_url"),
            "stars": item.get("stargazers_count", 0),
            "pushed_at": item.get("pushed_at"),
            "language": item.get("language"),
            "license": lic.get("spdx_id") or "NONE",
            "archived": bool(item.get("archived")),
            "description": sanitize_text(item.get("description")),
        })
    return out


def fetch_bus_factor_proxy(slug: str, token: str | None) -> dict[str, Any]:
    """Estimate contributor concentration from top 5 contributors."""
    try:
        contribs = http_get_json(f"https://api.github.com/repos/{slug}/contributors?per_page=5", token=token)
        if not isinstance(contribs, list) or not contribs:
            return {"sampled_contributors": 0, "top_contributor_share_pct": None}
        counts = [int(c.get("contributions", 0)) for c in contribs]
        total = sum(counts)
        top_pct = round((counts[0] / total) * 100, 1) if total > 0 else None
        return {"sampled_contributors": len(counts), "top_contributor_share_pct": top_pct}
    except (urllib.error.HTTPError, RuntimeError, ValueError):
        return {"sampled_contributors": 0, "top_contributor_share_pct": None}


def fetch_latest_release(slug: str, token: str | None) -> dict[str, Any]:
    """Fetch latest GitHub release tag and publish timestamp if present."""
    try:
        rel = http_get_json(f"https://api.github.com/repos/{slug}/releases/latest", token=token)
        return {
            "latest_release": sanitize_text(rel.get("tag_name"), 64),
            "release_published_at": rel.get("published_at"),
        }
    except (urllib.error.HTTPError, RuntimeError):
        return {"latest_release": None, "release_published_at": None}


def fetch_openssf_scorecard(slug: str) -> dict[str, Any] | None:
    """Query OpenSSF Scorecard public API; return None when not indexed."""
    try:
        data = http_get_json(
            f"https://api.securityscorecards.dev/projects/github.com/{slug}",
            github=False,
        )
        return {"score": data.get("score"), "date": data.get("date")}
    except (urllib.error.HTTPError, urllib.error.URLError, RuntimeError):
        return None


def vet_repository(slug: str, token: str | None, include_scorecard: bool) -> dict[str, Any]:
    """Collect deterministic health, license, CHAOSS, and surface-risk signals."""
    repo = http_get_json(f"https://api.github.com/repos/{slug}", token=token)
    pushed_at = repo.get("pushed_at")
    days_since_push: int | None = None
    if pushed_at:
        pushed_dt = dt.datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
        days_since_push = (dt.datetime.now(dt.timezone.utc) - pushed_dt).days

    has_tests = False
    has_ci = False
    has_security_md = False
    has_notice_or_patents = False
    build_manifests: list[str] = []

    try:
        contents = http_get_json(f"https://api.github.com/repos/{slug}/contents", token=token)
        if isinstance(contents, list):
            names = {item.get("name", "").lower(): item.get("name", "") for item in contents}
            has_tests = any(n in names for n in ("tests", "test", "__tests__", "spec"))
            has_security_md = "security.md" in names
            has_notice_or_patents = any(n in names for n in ("notice", "notice.txt", "notice.md", "patents"))
            build_manifests = sorted(orig for low, orig in names.items() if low in RISKY_MANIFESTS)
            if ".github" in names:
                gh_dir = http_get_json(f"https://api.github.com/repos/{slug}/contents/.github", token=token)
                if isinstance(gh_dir, list):
                    gh_names = {item.get("name", "").lower() for item in gh_dir}
                    has_ci = "workflows" in gh_names
                    has_security_md = has_security_md or ("security.md" in gh_names)
    except (urllib.error.HTTPError, RuntimeError):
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
    bus_proxy = fetch_bus_factor_proxy(slug, token)
    release_info = fetch_latest_release(slug, token)
    scorecard = fetch_openssf_scorecard(slug) if include_scorecard else None

    return {
        "repo": repo.get("full_name", slug),
        "url": repo.get("html_url", f"https://github.com/{slug}"),
        "status": status,
        "archived": archived,
        "fork": bool(repo.get("fork")),
        "default_branch": repo.get("default_branch"),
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
        "has_notice_or_patents": has_notice_or_patents,
        "build_manifests_to_inspect": build_manifests,
        **bus_proxy,
        **release_info,
        "openssf_scorecard": scorecard,
        "topics": [sanitize_text(t, 40) for t in repo.get("topics", [])[:10]],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Search & vet GitHub repositories via REST API.")
    parser.add_argument("repos", nargs="*", help="GitHub repo slugs (owner/repo) or URLs")
    parser.add_argument("--search", help="Search repositories using GitHub repo-search syntax")
    parser.add_argument("--limit", type=int, default=8, help="Max search results (default: 8)")
    parser.add_argument("--scorecard", action="store_true", help="Also query OpenSSF Scorecard API")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    if not args.search and not args.repos:
        parser.error("Provide at least one repo slug/URL or --search <query>.")

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    if args.search:
        try:
            hits = search_repositories(args.search, max(1, min(args.limit, 20)), token)
        except Exception as exc:
            print(json.dumps({"error": str(exc)}) if args.json else f"[ERROR] {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(hits, indent=2))
        else:
            for h in hits:
                flag = " [ARCHIVED]" if h["archived"] else ""
                print(
                    f"{h['repo']}{flag} | stars={h['stars']} | lang={h['language']} | "
                    f"license={h['license']} | pushed={h['pushed_at']} | {h['description']}"
                )
        return 0

    results: list[dict[str, Any]] = []
    for raw in args.repos:
        try:
            slug = parse_repo_slug(raw)
            results.append(vet_repository(slug, token, include_scorecard=args.scorecard))
        except Exception as exc:
            results.append({"repo": raw, "error": str(exc)})

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            if "error" in item:
                print(f"[ERROR] {item['repo']}: {item['error']}")
                continue
            sc = item["openssf_scorecard"]["score"] if item.get("openssf_scorecard") else "n/a"
            rel = item.get("latest_release") or "none"
            print(
                f"{item['repo']} | {item['status']} | stars={item['stars']} | "
                f"pushed={item['days_since_push']}d ago | license={item['license']} | "
                f"rel={rel} | top1_share={item['top_contributor_share_pct']}% | "
                f"tests={item['has_tests_dir']} | ci={item['has_ci_workflows']} | "
                f"sec_md={item['has_security_md']} | scorecard={sc} | "
                f"inspect={item['build_manifests_to_inspect']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
