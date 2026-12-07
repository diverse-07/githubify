# githubify

A **manual-trigger** agent skill (conforming to the [agentskills.io](https://agentskills.io) specification) that searches GitHub for preexisting, vetted open-source implementations before writing code from scratch.

Grounded in **OpenSSF Scorecard** (supply-chain security), **CHAOSS** (community sustainability), and **QSOS / OpenBRR / ISO 25010** (software reuse maturity).

## Key Features

- **Strict Manual Trigger:** Never hijacks normal coding tasks; activates only when you explicitly invoke `githubify` / `/githubify` or ask to check GitHub first.
- **Multi-Angle Discovery:** Uses GitHub search qualifiers (`archived:false`, `fork:false`, `pushed:>`, `stars:>`) across capability, awesome-list, and synonym queries.
- **Deterministic Vetting Script:** Includes a zero-dependency `scripts/vet_repo.py` helper that checks stars, commit recency, license, `tests/`, `.github/workflows/`, and `SECURITY.md` via the GitHub REST API.
- **100-Point Evaluation Rubric:** Scores functional fit, CHAOSS sustainability, engineering modularity, OpenSSF security heuristics, and license/IP compatibility.
- **Supply-Chain & Retrieval Safety:** Treats repo text as untrusted data, blocks blind install-script execution, prefers `safetensors`/`onnx` over `pickle`, and pins tags/SHAs.
- **Confirmation Gate:** Presents the top 2–3 vetted options and waits for your choice before cloning, installing, or copying anything.

## Repository Structure

```text
githubify/
├── SKILL.md                          # Main skill instructions (< 130 lines, progressive disclosure)
├── scripts/
│   └── vet_repo.py                   # Zero-dependency GitHub REST API vetting helper
├── references/
│   ├── evaluation-rubric.md          # OpenSSF + CHAOSS + QSOS/ISO 25010 scoring rubric
│   ├── search-operators.md           # Advanced GitHub search qualifiers & query templates
│   └── domain-playbooks.md           # Domain hints (ML/CV, Web, CLI, Data)
├── assets/
│   └── eval-queries.json             # Positive + negative trigger test suite
├── LICENSE                           # MIT License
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

## Usage Examples

- *"Use `githubify` to find a lightweight real-time object detection model in Python."*
- *"/githubify oauth2 pkce client in typescript"*
- *"Check GitHub for an existing PDF table extractor before we build one."*

### Running the Vetting Helper Directly
```bash
python scripts/vet_repo.py ultralytics/ultralytics
python scripts/vet_repo.py --json owner/repo-a owner/repo-b
```
