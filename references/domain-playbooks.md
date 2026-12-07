# Domain Playbooks for Githubify

Use these domain-specific search and vetting hints when scoping a request.

## 1. Machine Learning & Computer Vision
- **Cross-check model hubs:** Many GitHub ML/CV repos host weights on Hugging Face (`huggingface.co`), Kaggle, or GitHub Releases. Search both `site:github.com` and `site:huggingface.co` when looking for pretrained checkpoints.
- **Check hardware & CUDA compatibility:** Verify PyTorch/CUDA/ONNX Runtime versions against the user's environment before recommending.
- **Check dataset/model license separately from code license:** A repo may have an `MIT` codebase while its pretrained weights carry a `CC-BY-NC` (non-commercial) or custom license (common in research CV models). Always surface both.
- **Prefer inference-ready formats:** Look for `ONNX`, `TensorRT`, `safetensors`, or `torch.compile` support if the user is deploying to production or edge devices.

## 2. Web & Fullstack
- **Check framework major versions:** React 18 vs 19, Next.js Pages vs App Router, Tailwind v3 vs v4. Reject templates locked to deprecated major versions unless no modern alternative exists.
- **Audit bundle size & peer dependencies:** Prefer focused, zero-or-low-dependency packages over monolithic starter kits that drag in 50+ unused packages.
- **Check SSR / edge compatibility:** Confirm whether a library uses Node-only APIs (`fs`, `crypto`) if the target is browser or edge runtime.

## 3. CLI & Developer Tools
- **Check binary distribution:** Look for prebuilt binaries (GitHub Releases), Homebrew/Cargo/pipx support, or clean single-entrypoint scripts.
- **Check exit codes & `--json` / non-interactive flags:** If the tool will be composed in automation, verify it supports non-interactive flags.

## 4. Data & Pipelines
- **Check schema & connector maintenance:** Connectors (APIs, databases) rot quickly; prioritize repos with recent commits and active issue resolution.
- **Check streaming vs. in-memory assumptions:** Verify whether the repo loads entire datasets into RAM or streams/chunks them.
