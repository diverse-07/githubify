# Domain Playbooks for Githubify

## Table of Contents
1. [Machine Learning & Computer Vision](#1-machine-learning--computer-vision)
2. [Web & Frontend UI](#2-web--frontend-ui)
3. [Backend, Auth & Cryptography](#3-backend-auth--cryptography)
4. [Systems, FFI & Native Code](#4-systems-ffi--native-code)
5. [DevOps, IaC & Data Pipelines](#5-devops-iac--data-pipelines)

---

## 1. Machine Learning & Computer Vision
- **Cross-check model hubs:** Search both GitHub and Hugging Face (`huggingface.co`); many repos put only inference/training code on GitHub and host weights externally.
- **Code-vs-Weight license split:** Verify pretrained weights separately from code—`MIT`/`Apache-2.0` code frequently downloads `CC-BY-NC` (non-commercial) or custom RAIL weights.
- **Serialization & runtime fetch safety:**
  - Prefer `safetensors` or `onnx` over `.pkl`/`.pt`/`.pth` checkpoints (`pickle` allows arbitrary code execution via `__reduce__`).
  - Require `torch.load(..., weights_only=True)` when `.pt` is unavoidable.
  - Pin `revision="<commit_sha>"` on `hf_hub_download` and audit `torch.hub.load` / cloud-drive links (broken or unverified Google Drive URLs are a common failure mode).
- **Hardware alignment:** Check PyTorch 2.x, CUDA, cuDNN, TensorRT, or Apple `mps` compatibility; avoid repos requiring fragile custom C++/CUDA compilation unless truly needed.

## 2. Web & Frontend UI
- **Framework major versions & boundaries:** Verify React 18 vs 19, Next.js App Router (`"use client"` vs Server Components), and Tailwind v3 vs v4 compatibility.
- **Component extraction vs. monolithic deps:** Prefer standalone copyable primitives (e.g., headless UI/accessible component files) mapped to host CSS variables/tokens over heavy UI kits that cause style collisions.
- **Bundle & runtime check:** Verify SSR/Edge compatibility (no Node-only `fs`/`net` imports in browser/edge bundles) and WCAG accessibility basics.

## 3. Backend, Auth & Cryptography
- **Never trust obscure crypto/auth code:** For cryptography or OAuth2/OIDC/JWT, strongly prefer audited, widely adopted standards-compliant libraries over clever 100-line repos.
- **Check security anti-patterns:** Flag `MD5`/`SHA1` for security uses, ECB mode, non-constant-time comparisons (`==` on secrets/HMACs), `Math.random` for tokens, and `AGPL` contamination in SaaS/SSR network services.

## 4. Systems, FFI & Native Code (Rust, C++, Zig, Embedded)
- **ABI & architecture checks:** Verify `extern "C"` boundaries, `#![no_std]` compatibility, cross-platform SIMD (`x86_64` vs `aarch64`), and RTOS/pin/DMA conflicts on embedded targets.
- **Transitive copyleft & unsafe density:** Check dynamic/static linking against `GPL`/`LGPL` system libs, audit `unsafe {}` block density, and verify sanitizers (ASan/UBSan) or `cargo audit`.
- **Vendor path collision:** Never copy files blindly into `vendor/` in Go/PHP/Ruby repos (special compiler/autoloader semantics) or `.gitignore`-excluded folders—match host conventions (e.g., `third_party/`).

## 5. DevOps, IaC & Data Pipelines
- **Immutable pinning:** Pin Git-sourced Terraform modules, GitHub Actions (`uses: owner/action@<sha>`), and container image digests—never floating `@main` or `:latest`.
- **Static validation tools:** Validate with native non-executing linters first (`terraform validate`, `tflint`, `helm lint`, `kubeconform`, `actionlint`, `checkov`), and check RBAC least-privilege defaults.
- **Data/ETL:** Check streaming vs. in-memory assumptions, Arrow/Polars/DuckDB ABI versions, and API connector maintenance recency.
