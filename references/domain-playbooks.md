# Domain Playbooks for Githubify

## Table of Contents
1. [Machine Learning & Computer Vision](#1-machine-learning--computer-vision)
2. [Web & Fullstack](#2-web--fullstack)
3. [CLI & Developer Tools](#3-cli--developer-tools)
4. [Data & Pipelines](#4-data--pipelines)

---

## 1. Machine Learning & Computer Vision
- **Cross-check model hubs:** Many GitHub ML/CV repos host weights on Hugging Face (`huggingface.co`), Kaggle, or GitHub Releases. Search both `site:github.com` and `site:huggingface.co` when looking for pretrained checkpoints.
- **Separate code vs. weight licenses:** A repo may have an `MIT` codebase while its pretrained weights carry a `CC-BY-NC` (non-commercial) or custom license. Always surface both.
- **Check hardware & runtime compatibility:** Verify PyTorch, CUDA, ONNX Runtime, or Apple Silicon (`mps`) support against the user's environment.
- **Prefer safe, inference-ready formats:** Prefer `safetensors` or `onnx` over raw `.pkl`/`.pt` checkpoints (which can execute arbitrary code via `pickle`).

## 2. Web & Fullstack
- **Check framework major versions:** React 18 vs 19, Next.js Pages vs App Router, Tailwind v3 vs v4. Reject templates locked to deprecated major versions unless no modern alternative exists.
- **Audit bundle size & peer dependencies:** Prefer focused, low-dependency packages over monolithic starter kits that pull in dozens of unused packages.
- **Check SSR / edge compatibility:** Confirm whether a library uses Node-only APIs (`fs`, `net`) if the target is browser or edge runtime.

## 3. CLI & Developer Tools
- **Check binary distribution:** Look for prebuilt binaries (GitHub Releases), Homebrew/Cargo/pipx support, or clean single-entrypoint scripts.
- **Check automation ergonomics:** Verify non-interactive flags, `--json` output, and standard exit codes if the tool will be composed in scripts.

## 4. Data & Pipelines
- **Check connector freshness:** API/DB connectors rot quickly; prioritize repos with recent commits and active issue resolution.
- **Check memory model:** Verify whether the repo streams/chunks data or loads entire datasets into RAM.
