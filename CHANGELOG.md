# Changelog

## Unreleased — 2026-11-26

### Added
- L3 real-data experiment progress record with source provenance, spatial protocol, dataset counts, gates, limitations, and next actions.
- Repository links to the L3 execution status and Drive-backed evidence.

### Updated
- README and roadmap now distinguish completed dataset preparation from pending model training.
- Data governance records the Zenodo 15235602 source used for the first maize experiment and reiterates that MSDD remains blocked.

### Validation status
- L2 regression: 16/16 tests passed.
- Spatial robustness: 700 scenarios; zero reported quota, conservation, or determinism failures.
- L3 materialization: 88 tiles; 61 train / 13 validation / 14 independent test.
- Label repair: four zero-width boxes excluded; 15,497 annotations retained.
- YOLO11n training: not started because the Colab runtime had no available CUDA GPU.
- No model performance metrics are available.

### Change control
- Documentation-only update on `docs/l3-experiment-progress`.
- No code, notebook, source dataset, model weights, workflow, or `main` changes.
- No merge performed.

## 0.1.0 — 2026-11-08

- Criada a fundação da Fase 0.
- Adicionados contratos tipados de proveniência, observação, predição e incerteza.
- Adicionadas políticas de dados, ciência, segurança e validação.
- Adicionados testes estruturais sem dataset externo.
