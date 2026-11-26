# L3 — Experimental Progress Record

**Recorded:** 2026-11-26  
**Repository baseline:** `main` at `d5cded3f400b84c66f70bd0abd7bf8dcda6f0863`  
**Documentation branch:** `docs/l3-experiment-progress`  
**Execution environment:** Google Colab + Google Drive  
**Overall state:** `DATASET_READY_TRAINING_BLOCKED_GPU`

## Executive summary

The first real-data maize detection experiment has passed source inspection, spatial selection, ground-truth conversion, dataset materialization, and label-integrity repair. The resulting dataset is persisted in the user's Google Drive. Model training has **not** started because a CUDA GPU was unavailable in the Colab runtime and the hardware-accelerator option was disabled.

No model performance metrics exist yet. No training, validation, or test score is claimed.

## 1. Source data and provenance

- Dataset: Maize Seedlings / Bumbaca, Zenodo record [15235602](https://zenodo.org/records/15235602), DOI `10.5281/zenodo.15235602`.
- Declared source license recorded for this experiment: **CC BY 4.0**. Attribution and license notices must accompany any redistribution.
- Three source orthomosaics and three matching ground-truth shapefiles were inspected.
- Orthomosaics: four bands (RGB + alpha), CRS EPSG:32632.
- Ground-truth feature counts: 61,251; 30,547; and 55,374.
- Spatial association audit: each GT layer has a complete 100% spatial match to its corresponding orthomosaic; secondary overlap between GT 2/3 and neighboring mosaics was recorded and not treated as the primary association.
- The `score` attribute was not interpreted as a class label. The first experiment uses one explicit class: `maize_plant`.

Original source files remain preserved in Google Drive. The dataset and model artifacts are not committed to this repository.

## 2. Spatial protocol and L2 validation

- Spatial blocks: 20 m.
- Tile dimensions: 1024 × 1024 pixels.
- Spatial split: 70/15/15 target allocation, with a 5.12 m guard band.
- Selected sample: 88 tiles — 61 train, 13 validation, 14 independent test.
- The selected manifest is the stratified 88-tile selection; older 82-tile and 111-tile alternatives were not used.
- Recovered spatial/ground-truth modules passed the L2 regression suite: **16/16 tests**.
- A 700-scenario spatial regression reported zero global quota divergences, zero conservation failures, zero determinism failures; changing seed 42 to 43 changed 55 assignments.

These results validate the recorded code/data-preparation checks, not model performance.

## 3. Dataset materialization

Drive dataset path:

```text
ArqTechLabs/Agri-Intelligence/artifacts/datasets/
l3_yolo_maize_20261126T175709Z_validated
```

Materialization produced 88 RGB JPEG tiles (1024 × 1024) and corresponding YOLO label files.

Initial conversion dispositions:
- Train: 10,495 annotations.
- Validation: 2,346 annotations.
- Test: 2,660 annotations.
- Outside selected tiles: 130,835.
- Alpha-invalid: 833.
- Visible fraction below 50%: 3.

The first label audit found four degenerate boxes with zero normalized width (three in validation and one in test). They were excluded in a separate validated copy; no artificial box dimensions were introduced.

Final validated dataset:
- Images: 88 total (61 train / 13 validation / 14 test).
- Retained annotations: **15,497** (10,495 train / 2,343 validation / 2,659 test).
- Degenerate boxes removed: 4.
- Remaining boxes: finite, normalized, positive width and height; class ID 0.
- Image/label stems match for all splits.
- All 88 label files are present.

The original materialized dataset remains preserved alongside the separately validated copy. The four exclusions are documented in `label_repair_audit.json` inside the Drive dataset.

## 4. Model training status

**Not started.**

The Colab runtime did not expose CUDA, and the GPU accelerator selector was unavailable. The training cell stopped at the GPU preflight before loading YOLO11n or downloading model weights.

Planned configuration, subject to a GPU-enabled runtime:
- Model: YOLO11n.
- Maximum epochs: 20.
- Batch size: 2.
- Image size: 640.
- Seed: 42.
- Early stopping patience: 5.
- Workers: 2.
- Device: CUDA GPU.

The independent test split must remain excluded from model selection and training. It is reserved for final evaluation after training and validation decisions are complete.

No baseline, inference, trained weights, precision, recall, AP50, or mAP50-95 results are available. Do not report estimated or fabricated metrics.

## 5. Current gates

| Gate | Status | Evidence / limitation |
|---|---|---|
| Source inventory and CRS | PASS | Three orthomosaics and three GT layers inspected |
| GT-to-orthomosaic association | PASS | 100% primary spatial match for each pair |
| L2 spatial/GT regression | PASS | 16/16 tests |
| Spatial robustness regression | PASS | 700 scenarios; zero reported invariant failures |
| Stratified selection | PASS | 88 tiles; 61/13/14 |
| Dataset materialization | PASS | 88 RGB tiles and 15,501 converted annotations before repair |
| Label geometry repair | PASS | Four zero-width boxes excluded; 15,497 retained |
| GPU availability | BLOCKED | Colab accelerator unavailable |
| YOLO11n training | NOT STARTED | Awaiting GPU runtime |
| Independent test evaluation | PENDING | Must follow training; no metrics exist |

## 6. Next actions

1. Obtain an available CUDA GPU runtime (Colab when capacity returns or another approved GPU environment).
2. Re-run the read-only dataset preflight against the validated Drive copy; do not repeat materialization or label repair.
3. Record the exact runtime, GPU model, dependency versions, and model-weight checksum.
4. Execute the agreed baseline and YOLO11n training protocol, preserving logs and checkpoints in Drive.
5. Select the best checkpoint using validation only.
6. Evaluate once on the independent test split and publish actual metrics with support counts, configuration, and limitations.
7. Revisit the 2.4/2.5 phase status only after the corresponding software and experimental gates are evidenced.

## 7. Change-control and integrity

- No raw source imagery, orthomosaics, shapefiles, generated tiles, label datasets, model weights, or credentials were uploaded to GitHub as part of this record.
- No original source data was modified.
- No training was executed.
- No GitHub Actions or CI workflow was added.
- This documentation update is isolated on `docs/l3-experiment-progress`; it does not merge into `main`.
- The Drive manifests, checkpoints, and dataset are the execution evidence. This report is a concise repository-side status record, not a replacement for those artifacts.

**Current conclusion:** the real-data dataset is prepared and audited; the experiment is waiting for compute, not waiting for data preparation.
