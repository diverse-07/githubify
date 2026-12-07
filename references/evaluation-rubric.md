# Open-Source Evaluation Rubric

Synthesizes **OpenSSF Scorecard** (supply-chain security), **CHAOSS** (community sustainability), and **QSOS / OpenBRR / ISO 25010** (software reuse maturity), calibrated by adoption risk tier.

## Table of Contents
1. [Risk-Tier Calibration (Micro-Utility vs. Core Dependency)](#1-risk-tier-calibration-micro-utility-vs-core-dependency)
2. [100-Point Scoring Matrix](#2-100-point-scoring-matrix)
3. [CHAOSS Sustainability Signals](#3-chaoss-sustainability-signals)
4. [OpenSSF & Ecosystem Security Heuristics](#4-openssf--ecosystem-security-heuristics)
5. [Host-Aware License & IP Compatibility Matrix](#5-host-aware-license--ip-compatibility-matrix)

---

## 1. Risk-Tier Calibration (Micro-Utility vs. Core Dependency)

Never apply heavy enterprise bureaucracy to a 100-line helper, and never trust a single-author hobby script for production auth or infrastructure.

| Tier | Scope | What Actually Matters |
|------|-------|-----------------------|
| **Tier A: Micro-Utility / Snippet** | `< 500` LOC, minimal/zero deps, pure logic | Readable source, explicit permissive `LICENSE`, zero hidden network/install hooks. Single author (`bus factor = 1`) and older stable commits are **acceptable**. |
| **Tier B: Core Library / Model / Infra** | Framework, ML model, DB, Auth, IaC, CLI | Active CHAOSS signals (commits < 6–12 mo, responsive issues, bus factor >= 2), CI/tests, OSV/CVE hygiene, license & weight-license compatibility. |

---

## 2. 100-Point Scoring Matrix (Tier B)

| Dimension | Weight | What to Evaluate |
|-----------|--------|------------------|
| **Functional & Environment Fit** | 30 | Matches host runtime/OS/arch/GPU, API ergonomics, minimal integration friction |
| **CHAOSS Maintenance & Bus Factor** | 25 | Human commit recency (ignore bot-only bumps), release cadence, issue closure ratio, contributor diversity |
| **Engineering & Test Rigor (ISO 25010)** | 20 | `tests/` suite, passing CI, lockfile freshness, bounded transitive dependency footprint |
| **Supply-Chain Security (OpenSSF)** | 15 | No unexpected binary blobs, safe workflows, `SECURITY.md`, clean advisory check (`osv-scanner` / `pip-audit` / `npm audit`) |
| **License & IP Clarity** | 10 | Verified `LICENSE` compatible with host repo's own license; code-vs-weight split checked |

**Decision Thresholds:**
- **75–100:** Strong candidate — ready to shortlist.
- **50–74:** Viable with explicit caveats — surface risks (e.g., single maintainer, missing CI) in comparison table.
- **< 50:** Reject unless user relaxes constraints.

---

## 3. CHAOSS Sustainability Signals

- **Human vs. Bot Activity:** Distinguish real code/bugfix commits from automated `dependabot`/`renovate` bumps. A "recently pushed" repo with only bot bumps for 18 months is effectively dormant.
- **Contributor Absence Factor (Bus Factor):** Check top contributor concentration. High concentration (> 90% from 1 author) is a risk for Tier B dependencies, normal for Tier A utilities.
- **Issue & PR Responsiveness:** Check whether recent bug reports or PRs receive maintainer replies within weeks vs. sitting untouched.
- **Release Discipline:** Tagged releases (`v1.x.y`) and changelogs signal stability far better than unversioned `main` branches.

---

## 4. OpenSSF & Ecosystem Security Heuristics

- **OpenSSF Scorecard API:** Query `api.securityscorecards.dev/projects/github.com/<owner>/<repo>` when available, but expect missing entries on smaller repos—never auto-reject solely for lacking a Scorecard entry.
- **Dangerous CI Workflows:** Watch for `pull_request_target` with untrusted PR checkout in `.github/workflows/`.
- **Binary Artifacts:** Flag unexpected compiled blobs (`.exe`, `.so`, `.dll`, `.whl`, `.jar`) committed directly in git.
- **Native Ecosystem Audits:** Prefer native tools (`pip-audit`, `npm audit`, `cargo audit`, `govulncheck`, `osv-scanner`, `trivy`) over manual guesswork for transitive CVE checks.

---

## 5. Host-Aware License & IP Compatibility Matrix

Always check the **host repository's own license** during Step 0 (`RECON`) before scoring candidates.

| Candidate License | Permissive / Proprietary Host | GPL / AGPL Host | Notes |
|-------------------|-------------------------------|-----------------|-------|
| `Apache-2.0` | Safe | Safe (with GPLv3) | Includes explicit patent grant (Section 3); keep `NOTICE` |
| `MIT`, `BSD-2/3-Clause`, `ISC`, `Unlicense` | Safe | Safe | Preserve copyright & license header when vendoring |
| `LGPL-2.1/3.0`, `MPL-2.0` | Conditional | Safe | Dynamic linking / file-level isolation; warn user |
| `GPL-2.0/3.0`, `AGPL-3.0` | **Incompatible** | Safe (match version) | Viral copyleft; AGPL triggers on network/SSR use |
| `SSPL`, `BSL/BUSL`, `CC-BY-NC` | **Incompatible** | **Incompatible** | Source-available / non-commercial; block for commercial use |
| No `LICENSE` (`NONE` / `NOASSERTION`) | **All rights reserved** | **All rights reserved** | Inspect `LICENSE*` files directly (monorepos confuse GitHub API); **never copy** unlicensed code |
