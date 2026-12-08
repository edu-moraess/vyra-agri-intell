import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agri_intelligence.core.contracts import ArtifactEnvelope, Provenance


class ArtifactEnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.provenance = Provenance(
            source="vyra-agri-intel",
            method="ultralytics-yolo-adapter",
            version="1",
        )

    def test_envelope_preserves_versioned_artifact_and_provenance(self):
        envelope = ArtifactEnvelope(
            artifact_id="artifact-run-01",
            artifact_type="perception.detection_predictions",
            schema_version="1.0",
            created_at=datetime(2026, 12, 8, tzinfo=timezone.utc),
            provenance=self.provenance,
            payload_sha256="a" * 64,
            payload=({"prediction_id": "p-1"},),
            metadata={"image_id": "image-01", "run_id": "run-01"},
        )
        self.assertEqual(envelope.artifact_type, "perception.detection_predictions")
        self.assertEqual(envelope.provenance.method, "ultralytics-yolo-adapter")
        self.assertEqual(envelope.payload_sha256, "a" * 64)
        self.assertEqual(envelope.metadata["run_id"], "run-01")

    def test_rejects_missing_identity_or_schema(self):
        values = {
            "artifact_id": "artifact-1",
            "artifact_type": "perception.predictions",
            "schema_version": "1.0",
            "created_at": datetime.now(timezone.utc),
            "provenance": self.provenance,
            "payload_sha256": "b" * 64,
            "payload": (),
        }
        for key in ("artifact_id", "artifact_type", "schema_version"):
            invalid = dict(values)
            invalid[key] = " "
            with self.subTest(key=key), self.assertRaises(ValueError):
                ArtifactEnvelope(**invalid)

    def test_rejects_naive_timestamp_and_invalid_checksum(self):
        values = {
            "artifact_id": "artifact-1",
            "artifact_type": "perception.predictions",
            "schema_version": "1.0",
            "created_at": datetime(2026, 12, 8),
            "provenance": self.provenance,
            "payload_sha256": "b" * 64,
            "payload": (),
        }
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            ArtifactEnvelope(**values)

        values["created_at"] = datetime.now(timezone.utc)
        values["payload_sha256"] = "invalid"
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            ArtifactEnvelope(**values)

    def test_rejects_invalid_provenance_and_metadata(self):
        values = {
            "artifact_id": "artifact-1",
            "artifact_type": "perception.predictions",
            "schema_version": "1.0",
            "created_at": datetime.now(timezone.utc),
            "provenance": object(),
            "payload_sha256": "b" * 64,
            "payload": (),
        }
        with self.assertRaisesRegex(ValueError, "Provenance"):
            ArtifactEnvelope(**values)

        values["provenance"] = self.provenance
        values["metadata"] = []
        with self.assertRaisesRegex(ValueError, "mapping"):
            ArtifactEnvelope(**values)


if __name__ == "__main__":
    unittest.main()
