# ADR-0011 — Optional Ultralytics adapter and artifact envelope

- **Status:** Implemented in `feature/agri-yolo11-adapter`; runtime validation pending.
- **Date:** 2026-12-08

## Context

The repository already provides backend-neutral image, tile, detection, run-manifest,
and post-processing contracts, plus a deterministic fake backend. The VYRA Agri-Intel
prototype now has an existing YOLO11n B0 checkpoint that should be connectable without
making Ultralytics a dependency of the domain core.

The wider VYRA ecosystem also needs a versioned envelope for transporting typed
artifacts with their provenance and payload checksum.

## Decisions

1. Keep `core` independent of Ultralytics, Torch, NumPy, and Pillow.
2. Add `UltralyticsYOLOAdapter` as an explicit optional backend. Importing its module
   does not load Ultralytics or Pillow; those imports occur only when loading weights
   or executing inference.
3. Require RGB, three-channel, uint8 immutable image bytes. Convert the frame to a
   Pillow RGB image at the adapter boundary.
4. Map backend XYXY pixel boxes to `BoundingBox2D` using the exact input frame and
   coordinate space. Reject malformed or out-of-frame boxes; do not silently clip.
5. Require an explicit class mapping when backend class names cannot safely identify
   the project taxonomy. Unknown class IDs are errors, not guessed labels.
6. Identify the loaded checkpoint using its SHA-256 as `model_version`; preserve
   run ID, frame ID, model name, class, score, and tile provenance on every prediction.
7. Declare Ultralytics as the optional `vision-yolo` extra. Pillow remains the
   separate optional `image` extra.
8. Add `ArtifactEnvelope` to the core using the existing `Provenance` contract.
   It carries artifact identity/type/schema version, timezone-aware creation time,
   payload SHA-256, opaque payload, and metadata. The core does not serialize or
   reinterpret payload contents.

## Validation

- Unit tests use a fake predictor and a mocked Pillow boundary; they do not load
  weights or execute real inference.
- Runtime validation with the existing B0 checkpoint is a separate controlled step.
- No dataset is downloaded, no checkpoint is modified, no training is started, and
  no benchmark claim is made by this adapter implementation.
