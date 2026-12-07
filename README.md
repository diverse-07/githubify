# githubify

A **manual-trigger** agent skill that searches GitHub for preexisting, vetted open-source implementations (libraries, ML/CV models, starter templates, or reference repos) before writing code from scratch.

## Key Features

- **Strict Manual Trigger:** Never hijacks normal coding tasks; activates only when you explicitly invoke `githubify` (or ask to search GitHub first).
- **Multi-Angle Discovery:** Searches by capability, curated awesome-lists, and domain synonyms (`gh` CLI with web-search fallback).
- **Health & License Vetting:** Filters out abandoned, unverified, or license-incompatible repos (including separate code vs. model-weight license checks for ML/CV).
- **Supply-Chain & Retrieval Safety:** Treats repo text as untrusted data, blocks blind install-script execution, prefers `safetensors`/`onnx` over `pickle`, and pins tags/SHAs.
- **Confirmation Gate:** Presents a concise comparison of the top 2–3 vetted options and waits for your choice before cloning, installing, or copying anything.

## Repository Structure

```text
githubify/
├── SKILL.md                      # Main skill instructions (Antigravity / Agent Skills spec)
├── references/
│   └── domain-playbooks.md       # Domain hints (ML/CV, Web, CLI, Data)
├── LICENSE                       # MIT License
└── README.md
```

## Installation

### Antigravity (Global)
Clone into your global skills directory:
```bash
git clone https://github.com/diverse-07/githubify.git ~/.gemini/config/skills/githubify
```

### Antigravity (Per-Project)
Clone into your project's `.agents/skills/` directory:
```bash
git clone https://github.com/diverse-07/githubify.git .agents/skills/githubify
```

### Claude Code / Codex / Cursor
Copy or clone this repository into your agent's skills directory (e.g., `~/.claude/skills/githubify` or `.agents/skills/githubify`).

## Usage Examples

- *"Use `githubify` to find a lightweight real-time object detection model in Python."*
- *"Use `githubify` to check GitHub for an existing OAuth2 PKCE client in TypeScript before we write one."*
