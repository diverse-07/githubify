# GitHub Search Operators & Relaxation Protocol

## Table of Contents
1. [Repository Search vs. Code Search (Do Not Mix!)](#1-repository-search-vs-code-search-do-not-mix)
2. [Multi-Angle Query Templates](#2-multi-angle-query-templates)
3. [Zero-Candidate Relaxation Protocol](#3-zero-candidate-relaxation-protocol)
4. [Web Search & Non-GitHub Fallbacks](#4-web-search--non-github-fallbacks)

---

## 1. Repository Search vs. Code Search (Do Not Mix!)

GitHub exposes two separate search engines with **incompatible qualifiers**:

### Repository Search (`/search/repositories` or `gh search repos`)
Supports metadata filters; **does NOT support `filename:` or `path:`**:
- `language:<lang>` — primary repo language (`python`, `typescript`, `rust`, `go`)
- `stars:>N` — star floor (`stars:>50`, `stars:10..500`)
- `pushed:>YYYY-MM-DD` — recent commit activity
- `license:<spdx>` — SPDX license (`mit`, `apache-2.0`, `bsd-3-clause`)
- `topic:<tag>` — curated topic (`computer-vision`, `rag`, `terraform-module`)
- `archived:false fork:false` — strip dead archives and noise forks
- `in:name,description,readme` — scope keyword matching

### Code Search (`/search/code` or `gh search code`)
Supports file/symbol filters; **does NOT support `stars:`, `pushed:`, or `license:`**:
- `filename:<name>` — exact manifest or entrypoint (`filename:hubconf.py`, `filename:Chart.yaml`, `filename:Cargo.toml`)
- `path:<dir>` — structural folder (`path:components/`, `path:fuzz/`, `path:models/`)
- `language:<lang>` — file language

> **Rule:** Discover repos via **Repository Search** (or `vet_repo.py --search`), or locate exact files via **Code Search**—never combine `filename:`/`path:` with `stars:`/`pushed:`/`license:` in the same query.

---

## 2. Multi-Angle Query Templates

Run **2–3 distinct search angles** to avoid missing the best implementation due to naming quirks:

1. **Direct Capability:**
   `"<task>" language:<lang> archived:false fork:false stars:>50 pushed:>YYYY-MM-DD`
2. **Ecosystem / Curated Awesome-List:**
   `"awesome <domain>" archived:false stars:>100`
3. **Protocol / Algorithm / Standard Synonym:**
   `"<algorithm OR RFC OR format>" language:<lang> archived:false fork:false`
4. **Structural Code Search (for single-file modules/primitives):**
   `"<symbol-or-api>" filename:<manifest-or-ext> language:<lang>`

---

## 3. Zero-Candidate Relaxation Protocol

If strict filters yield 0 viable candidates, **never silently fail or invent repos**. Relax constraints in this order (while **never** relaxing security checks):

1. Lower `stars:>` floor (e.g., `stars:>100` → `stars:>10` or drop `stars:` for niche scientific/hardware domains).
2. Remove `license:` qualifier from the query (monorepos and multi-license repos often report `NOASSERTION` to GitHub's API even when MIT/Apache-2.0 files exist inside).
3. Widen `pushed:>` window (stable, feature-complete Tier A utilities often need no commits for 1–3 years).
4. Search alternative hubs & formats: **Hugging Face Hub** (ML/CV), **GitLab / Codeberg**, **GitHub Gists**, or official papers/benchmarks (`paperswithcode`, `arXiv` repo links).
5. If still empty, trigger the **Escape Hatch**: summarize queries attempted and ask the user whether to relax scope or implement natively.

---

## 4. Web Search & Rate-Limit Fallbacks

- **Rate Limits:** GitHub REST Search allows **10 req/min unauthenticated** (30 req/min authenticated with `GITHUB_TOKEN`/`GH_TOKEN`). Core REST allows 60 req/hr unauthenticated (5,000 req/hr authenticated).
- **When `gh` CLI is absent or API is rate-limited:** Fall back to `python scripts/vet_repo.py --search "..."` (uses GitHub REST Search) or web search (`site:github.com "<task>" "<language>"`, `site:github.com "awesome-<domain>"`), then inspect raw `LICENSE*` and `README` directly.
