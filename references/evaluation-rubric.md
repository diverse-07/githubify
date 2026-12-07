# Open-Source Evaluation Rubric

Synthesizes **OpenSSF Scorecard** (supply-chain security), **CHAOSS** (community sustainability), and **QSOS / OpenBRR / ISO 25010** (software reuse maturity).

## Table of Contents
1. [Scoring Dimensions (100-Point Scale)](#1-scoring-dimensions-100-point-scale)
2. [CHAOSS Sustainability Signals](#2-chaoss-sustainability-signals)
3. [OpenSSF Security Heuristics](#3-openssf-security-heuristics)
4. [License & IP Matrix](#4-license--ip-matrix)

---

## 1. Scoring Dimensions (100-Point Scale)

| Dimension | Weight | What to Check |
|-----------|--------|---------------|
| **Functional & Stack Fit** | 30 | Matches target language/runtime, hardware constraints, and required I/O contract |
| **Maintenance & Community (CHAOSS)** | 25 | Recent commits (`pushed_at`), release cadence, issue/PR closure ratio, bus factor |
| **Engineering & Modularity (ISO 25010)** | 20 | `tests/` directory, CI workflows, clean dependency manifest, modular API |
| **Security & Supply Chain (OpenSSF)** | 15 | No binary blobs, safe workflows, pinned deps, `SECURITY.md`, no known CVEs |
| **License & IP Clarity** | 10 | Explicit `LICENSE` file compatible with target project |

**Thresholds:**
- **75–100:** Strong candidate — safe to adopt.
- **50–74:** Viable with caveats — surface specific risks (e.g., low bus factor or missing tests).
- **< 50:** Reject — do not recommend unless user relaxes constraints.

---

## 2. CHAOSS Sustainability Signals

- **Contributor Absence Factor (Bus Factor):** Check top contributors. If 1 person authored > 90% of commits and has been inactive for > 12 months, flag high abandonment risk.
- **Time to First Response & Closure Ratio:** Scan recent issues/PRs. Unanswered issues piling up over months indicate an unmaintained repo even if star count is high.
- **Release Frequency:** Prefer repos with tagged releases (`v1.x.y`) and changelogs over unversioned `main`-only repos.

---

## 3. OpenSSF Security Heuristics

- **CI & Automated Tests:** Presence of `.github/workflows/` running tests on PRs.
- **Dangerous Workflows:** Beware `pull_request_target` combined with untrusted PR checkout in GitHub Actions.
- **Binary Artifacts:** Flag unexpected compiled binaries, `.exe`, `.so`, or `.whl` blobs committed directly into source control.
- **Dependency Hygiene:** Check for `dependabot.yml` / `renovate.json`, bounded dependency versions, and minimal transitive bloat.
- **Security Policy:** Presence of `SECURITY.md` or vulnerability reporting instructions.

---

## 4. License & IP Matrix

| License | Category | Patent Grant | Guidance |
|---------|----------|--------------|----------|
| `Apache-2.0` | Permissive | Explicit | Best default for commercial/production reuse |
| `MIT`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC` | Permissive | Implicit/None | Safe; preserve copyright & license notice |
| `LGPL-2.1`, `LGPL-3.0`, `MPL-2.0` | Weak Copyleft | Varies | Safe if dynamically linked or isolated at file level; warn user |
| `GPL-2.0`, `GPL-3.0`, `AGPL-3.0`, `SSPL` | Strong Copyleft | Varies | Incompatible with proprietary/permissive apps; require explicit approval |
| `CC-BY-NC` / Research-only | Non-Commercial | None | Common in ML weights; block for commercial projects |
| No `LICENSE` file | All Rights Reserved | None | **Never copy code**; reference concepts only |
