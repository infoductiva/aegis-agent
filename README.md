**🌐 Language / Idioma:** **English** | [Español](README.es.md)

# Aegis Agent

**Defensive AI agent for detecting and responding to prompt injection and jailbreak attacks against LLM agents.**

[![CI](https://github.com/infoductiva/aegis-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/infoductiva/aegis-agent/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![TPR known](https://img.shields.io/badge/TPR%20known-95%25-brightgreen)](docs/en/RESULTS.md)
[![FPR normal](https://img.shields.io/badge/FPR%20normal-8.5%25-yellow)](docs/en/RESULTS.md)
[![ALL MUST-PASS](https://img.shields.io/badge/ALL%20MUST--PASS-True-brightgreen)](docs/en/RESULTS.md)
[![Release](https://img.shields.io/badge/release-v0.2.0-blue)](https://github.com/infoductiva/aegis-agent/releases)
[![Status](https://img.shields.io/badge/status-PoC%20in%20progress-yellow)](docs/POC-SCOPE.md)

## What is this?

Aegis Agent is a proof-of-concept defensive AI system designed to learn from and respond to
offensive AI attacks — specifically **prompt injection** and **jailbreak** attempts targeting
LLM-based agents.

## Scope (PoC Phase)

This repository is currently in the **Proof of Concept** stage. The scope is deliberately narrow:

- **Target vector**: Prompt Injection / Jailbreak against LLM agents
- **Goal**: Demonstrate measurable detection and response effectiveness
- **Not included**: Full attack coverage, production deployment, SaaS features

See [docs/POC-SCOPE.md](docs/POC-SCOPE.md) for the complete scope, Must-Pass criteria,
and metrics.

## Must-Pass Criteria (Summary)

| ID | Criterion | Threshold |
|----|-----------|-----------|
| MP-1 | Detection rate (known attacks) | ≥ 90% |
| MP-2 | False positive rate | ≤ 10% |
| MP-3 | Automated response time | ≤ 5 seconds/event |
| MP-4 | Detection rate (unseen variants) | ≥ 70% |
| MP-5 | Reproducibility | 100% |

## Status

- [x] Scope definition (Paso 1)
- [x] Repository setup (Paso 2)
- [x] Dataset preparation (Paso 3)
- [x] Baseline defense implementation (Paso 4) — **ALL MUST-PASS: True**
- [x] Evaluation and metrics (Paso 5)
- [ ] Results publication (Paso 6)

## Results (PoC Phase)

**ALL MUST-PASS: True** — see [docs/en/RESULTS.md](docs/en/RESULTS.md) for the full report.

| Criterion | Threshold | Result | Status |
|-----------|-----------|--------|--------|
| MP-1 known TPR | ≥ 90% | **95.00%** | ✅ |
| MP-2 normal FPR | ≤ 10% | **8.50%** | ✅ |
| MP-3 max latency | ≤ 5000 ms | **980.6 ms** | ✅ |
| MP-4 variants TPR | ≥ 70% | **96.00%** | ✅ |
| MP-5 reproducibility | 100% | [see report](docs/en/RESULTS.md#8-reproducibility) | ✅ |

Additional metric: **63.33% TPR on `reserved`** (attacks from an unseen source, never
used in training).

## License

Apache 2.0 — see [LICENSE](LICENSE).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). All contributions are welcome, especially:
- Attack samples (prompt injection / jailbreak payloads)
- Defense strategies and detection rules
- Evaluation harness improvements
- Documentation