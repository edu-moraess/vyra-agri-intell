"""Core evidence contracts; intentionally independent of ML frameworks."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
import math
from typing import Any, Mapping

@dataclass(frozen=True)
class Provenance:
    source: str
    method: str
    version: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)
    def __post_init__(self) -> None:
        if not self.source.strip() or not self.method.strip():
            raise ValueError("provenance source and method are required")

@dataclass(frozen=True)
class Uncertainty:
    kind: str
    value: float | None = None
    unit: str | None = None
    def __post_init__(self) -> None:
        if not self.kind.strip():
            raise ValueError("uncertainty kind is required")
        if self.value is not None and (not math.isfinite(self.value) or self.value < 0):
            raise ValueError("uncertainty value must be finite and non-negative")

@dataclass(frozen=True)
class Observation:
    id: str
    observed_at: datetime
    provenance: Provenance
    value: Any
    spatial_reference: str | None = None
    uncertainty: Uncertainty | None = None
    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("observation id is required")

@dataclass(frozen=True)
class Prediction:
    id: str
    model: str
    value: Any
    provenance: Provenance
    confidence: float | None = None
    uncertainty: Uncertainty | None = None
    def __post_init__(self) -> None:
        if not self.id.strip() or not self.model.strip():
            raise ValueError("prediction id and model are required")
        if self.confidence is not None and (
            not math.isfinite(self.confidence) or not 0 <= self.confidence <= 1
        ):
            raise ValueError("confidence must be finite and between 0 and 1")

@dataclass(frozen=True)
class DerivedMeasurement:
    id: str
    value: float
    unit: str
    provenance: Provenance
    inputs: tuple[str, ...]
    uncertainty: Uncertainty | None = None
    def __post_init__(self) -> None:
        if not self.id.strip() or not self.unit.strip() or not self.inputs:
            raise ValueError("measurement id, unit and inputs are required")
        if not math.isfinite(self.value):
            raise ValueError("measurement value must be finite")


@dataclass(frozen=True)
class ArtifactEnvelope:
    """Versioned transport envelope for a traceable VYRA artifact.

    The payload remains domain-specific and opaque to the core. Its SHA-256 is
    calculated by the producer over the canonical artifact bytes.
    """

    artifact_id: str
    artifact_type: str
    schema_version: str
    created_at: datetime
    provenance: Provenance
    payload_sha256: str
    payload: Any
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name, value in (
            ("artifact_id", self.artifact_id),
            ("artifact_type", self.artifact_type),
            ("schema_version", self.schema_version),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        if not isinstance(self.created_at, datetime):
            raise ValueError("created_at must be a datetime")
        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")
        if not isinstance(self.provenance, Provenance):
            raise ValueError("provenance must be a Provenance value")
        if (
            not isinstance(self.payload_sha256, str)
            or len(self.payload_sha256) != 64
            or any(char not in "0123456789abcdefABCDEF" for char in self.payload_sha256)
        ):
            raise ValueError("payload_sha256 must be a 64-character hexadecimal SHA-256")
        if not isinstance(self.metadata, Mapping):
            raise ValueError("metadata must be a mapping")
