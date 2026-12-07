# githubify

A **manual-trigger** Agent Skill ([agentskills.io](https://agentskills.io) v3.0) that discovers, vets, and safely integrates preexisting open-source implementations from GitHub before writing code from scratch.

Synthesized from **100 independent from-scratch domain × methodology drafts** + adversarial critique, grounded in **OpenSSF Scorecard**, **CHAOSS**, and **QSOS / OpenBRR / ISO 25010 / SBOM** principles.

## Key Features

- **Strict Manual-Only Trigger:** Uses `disable-model-invocation: true` plus strict frontmatter policy so it never hijacks routine coding, debugging, or package-install prompts.
- **Host-Aware Recon (Step 0):** Inspects your project's own license, installed dependencies, package manager, and `.gitignore`/vendor layout before searching externally.
- **Risk-Tiered Vetting:** Separates **Tier A micro-utilities** (`< 500` LOC, permissive license, low ceremony) from **Tier B core dependencies** (CHAOSS bus factor & human commit velocity, tests/CI, OpenSSF Scorecard, native CVE audit).
- **Zero-Dependency Discovery & Vetting CLI (`scripts/vet_repo.py`):**
  - `--search` queries GitHub REST Repository Search (works even without `gh` CLI).
  - Repo vetting queries stars, push recency, SPDX license, latest release, CHAOSS top-contributor concentration, `tests/`/`.github/workflows`/`SECURITY.md`, build-hook surface (`setup.py`, `package.json`, `build.rs`, `CMakeLists.txt`), and optional `--scorecard` (OpenSSF Scorecard API).
- **Supply-Chain & Prompt-Injection Hygiene:** Zero-execution static inspection before running untrusted code, source-vs-registry TOCTOU awareness, ML code-vs-weight license checks (`safetensors`/`onnx` over `pickle`), and immutable SHA pinning.

## Repository Structure

```text
githubify/
├── SKILL.md                             # Lean (< 115 lines) routing workflow + disable-model-invocation: true
├── scripts/
│   └── vet_repo.py                      # Zero-dependency GitHub REST search + CHAOSS/OpenSSF vetting CLI
├── references/
│   ├── evaluation-rubric.md             # Risk-tiered OpenSSF + CHAOSS + QSOS/ISO 25010 + Host-Aware License Matrix
│   ├── search-operators.md              # Repo Search vs Code Search separation + Zero-Candidate Relaxation Protocol
│   ├── domain-playbooks.md              # ML/CV, Web/UI, Auth/Crypto, Systems/FFI, DevOps/Data hazards
│   └── security-and-lifecycle.md        # Sandbox reality, TOCTOU, prompt-injection hygiene, Upgrade/Rollback
├── assets/
│   └── eval-queries.json                # Positive trigger & negative control evaluation suite
├── LICENSE                              # MIT License
└── README.md
```

## Installation

### Antigravity (Global)
```bash
git clone https://github.com/diverse-07/githubify.git ~/.gemini/config/skills/githubify
```

### Antigravity (Per-Project)
```bash
git clone https://github.com/diverse-07/githubify.git .agents/skills/githubify
```

### Claude Code / Codex / Cursor
Clone into your agent's skills directory (e.g., `~/.claude/skills/githubify` or `.agents/skills/githubify`).

## CLI Helper Usage

```bash
# Search GitHub without gh CLI
python scripts/vet_repo.py --search "object detection language:python archived:false stars:>200"

# Vet candidate repositories (with OpenSSF Scorecard lookup)
python scripts/vet_repo.py --scorecard ultralytics/ultralytics facebookresearch/sam2

# Machine-readable JSON output
python scripts/vet_repo.py --json --scorecard owner/repo
```
