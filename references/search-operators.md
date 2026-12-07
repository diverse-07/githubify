# GitHub Search Operators & Query Patterns

## Table of Contents
1. [Essential GitHub Search Qualifiers](#1-essential-github-search-qualifiers)
2. [Multi-Angle Query Templates](#2-multi-angle-query-templates)
3. [Web Search Fallback Patterns](#3-web-search-fallback-patterns)

---

## 1. Essential GitHub Search Qualifiers

Use these qualifiers in `gh search repos` or GitHub's search bar to cut noise immediately:

| Qualifier | Purpose | Example |
|-----------|---------|---------|
| `archived:false fork:false` | Exclude dead/archived & duplicate forks | `archived:false fork:false` |
| `language:<lang>` | Filter by primary language | `language:python`, `language:typescript` |
| `stars:>N` | Filter out toy/one-off repos | `stars:>100` (or `stars:>20` for niche domains) |
| `pushed:>YYYY-MM-DD` | Enforce recent activity | `pushed:>2025-06-01` |
| `license:<spdx>` | Enforce license upfront | `license:mit license:apache-2.0` |
| `topic:<tag>` | Target curated ecosystem tags | `topic:computer-vision`, `topic:cli` |
| `in:name,description,readme` | Control where keywords match | `"object detection" in:description,readme` |

---

## 2. Multi-Angle Query Templates

Always run **2–3 angles** before concluding nothing exists:

1. **Direct Capability:**
   `gh search repos "<task>" language:<lang> archived:false fork:false stars:>50 --sort stars --limit 10`
2. **Ecosystem / Curated List:**
   `gh search repos "awesome <domain>" archived:false --sort stars --limit 5`
3. **Algorithm / Standard / Protocol Synonym:**
   `gh search repos "<algorithm OR standard>" language:<lang> pushed:>2025-01-01 --limit 10`

---

## 3. Web Search Fallback Patterns

When `gh` CLI is unavailable, use web search scoped to GitHub:
- `site:github.com "<task>" "<language>" stars`
- `site:github.com "awesome-<domain>"`
- `site:github.com "<algorithm>" inference OR benchmark python`
