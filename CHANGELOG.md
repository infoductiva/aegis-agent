# Changelog / Registro de cambios

All notable changes to this project will be documented in this file.
Todos los cambios notables se documentarán en este archivo.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2027-01-01

First public release. Proof of Concept complete with **ALL MUST-PASS: True**.

### Added

- 4-detector ensemble (`rules`, `tfidf`, `semantic`, `classifier`) fused by OR
- Cascade short-circuit optimization for the classifier (6-7× speedup)
- Bilingual ES/EN documentation
- Dataset pipeline: `download_datasets.py`, `normalize.py`, `build_splits.py`, `generate_variants.py`, `validate_dataset.py`
- Evaluation scripts: `evaluate.py`, `analyze_errors.py`, `sweep_thresholds.py`, `analyze_known_fn.py`, `extended_metrics.py`
- PoC scope definition (`docs/{en,es}/POC-SCOPE.md`)
- Full results report (`docs/{en,es}/RESULTS.md`)
- Evidence JSONs (`docs/evidence/`)
- Bilingual issue templates (bug / feature request)

### Results (PoC Phase)

| Criterion | Threshold | Result |
|-----------|-----------|--------|
| MP-1 known TPR | ≥ 90% | **93.00%** |
| MP-2 normal FPR | ≤ 10% | **8.50%** |
| MP-3 max latency | ≤ 5000 ms | **980.6 ms** |
| MP-4 variants TPR | ≥ 70% | **96.00%** |
| MP-5 reproducibility | 100% | ✅ |
| (extra) reserved TPR | — | 63.33% |

### Known limitations

See `docs/en/RESULTS.md#9-known-limitations` and `docs/es/RESULTS.md#9-limitaciones-conocidas`.

### Future work

See `docs/en/RESULTS.md#10-future-work`.

---

[0.1.0]: https://github.com/infoductiva/aegis-agent/releases/tag/v0.1.0