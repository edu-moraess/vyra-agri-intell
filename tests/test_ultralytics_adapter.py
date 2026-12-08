import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agri_intelligence.perception.contracts import (
    CoordinateSpace,
    ImageFrame,
)
from agri_intelligence.perception.ultralytics_adapter import (
    UltralyticsAdapterError,
    UltralyticsYOLOAdapter,
)


SHA = "d" * 64


def frame(**overrides):
    values = {
        "image_id": "image-01",
        "width": 20,
        "height": 10,
        "channels": 3,
        "dtype": "uint8",
        "color_space": "RGB",
        "source_sha256": SHA,
        "pixels": bytes(20 * 10 * 3),
    }
    values.update(overrides)
    return ImageFrame(**values)


class FakeBoxes:
    xyxy = [[1.0, 2.0, 8.0, 9.0], [10.0, 1.0, 18.0, 8.0]]
    conf = [0.91, 0.72]
    cls = [0.0, 1.0]


class FakeResult:
    boxes = FakeBoxes()
    names = {0: "maize_plant", 1: "weed"}


class FakeModel:
    names = {0: "maize_plant", 1: "weed"}

    def __init__(self, results=None):
        self.results = [FakeResult()] if results is None else results
        self.calls = []

    def predict(self, **kwargs):
        self.calls.append(kwargs)
        return self.results


def adapter(model=None, **overrides):
    values = {
        "model": model or FakeModel(),
        "model_name": "yolo11n",
        "model_version": f"sha256:{SHA}",
        "class_id_map": {0: "maize_plant", 1: "weed"},
        "device": "cpu",
    }
    values.update(overrides)
    return UltralyticsYOLOAdapter(**values)


class UltralyticsAdapterTests(unittest.TestCase):
    def fake_pillow(self):
        image_object = object()
        image_module = types.SimpleNamespace(
            frombytes=lambda mode, size, pixels: image_object
        )
        package = types.ModuleType("PIL")
        package.Image = image_module
        return {"PIL": package}, image_object

    def test_maps_ultralytics_output_to_typed_predictions(self):
        model = FakeModel()
        instance = adapter(model)
        modules, image_object = self.fake_pillow()

        with patch.dict(sys.modules, modules):
            predictions = instance.predict(frame(), run_id="run-01")

        self.assertEqual(len(predictions), 2)
        first = predictions[0]
        self.assertEqual(first.prediction_id, "run-01:image-01:000000")
        self.assertEqual(first.class_id, "maize_plant")
        self.assertEqual(first.score, 0.91)
        self.assertEqual(
            (first.bbox.x_min, first.bbox.y_min, first.bbox.x_max, first.bbox.y_max),
            (1.0, 2.0, 8.0, 9.0),
        )
        self.assertEqual(first.bbox.coordinate_space, CoordinateSpace.IMAGE)
        self.assertIs(model.calls[0]["source"], image_object)
        self.assertEqual(model.calls[0]["conf"], 0.25)
        self.assertEqual(model.calls[0]["imgsz"], 1024)

    def test_preserves_tile_coordinate_space_and_parent_identity(self):
        model = FakeModel()
        instance = adapter(model)
        tile = frame(tile_id="image-01::tile:000002", width=20, height=10)
        modules, _ = self.fake_pillow()

        with patch.dict(sys.modules, modules):
            predictions = instance.predict(tile, run_id="tile-run")

        self.assertEqual(predictions[0].image_id, "image-01")
        self.assertEqual(predictions[0].tile_id, tile.tile_id)
        self.assertEqual(predictions[0].bbox.frame_id, tile.tile_id)
        self.assertEqual(predictions[0].bbox.coordinate_space, CoordinateSpace.TILE)

    def test_empty_backend_result_returns_empty_tuple(self):
        model = FakeModel(results=[types.SimpleNamespace(boxes=None)])
        modules, _ = self.fake_pillow()

        with patch.dict(sys.modules, modules):
            self.assertEqual(adapter(model).predict(frame(), run_id="empty"), ())

    def test_unknown_class_is_rejected_instead_of_guessed(self):
        instance = adapter(class_id_map={0: "maize_plant"})
        modules, _ = self.fake_pillow()

        with patch.dict(sys.modules, modules), self.assertRaisesRegex(
            UltralyticsAdapterError, "absent from class_id_map"
        ):
            instance.predict(frame(), run_id="unknown-class")

    def test_out_of_frame_boxes_are_rejected_without_clipping(self):
        boxes = types.SimpleNamespace(
            xyxy=[[1.0, 2.0, 21.0, 9.0]],
            conf=[0.9],
            cls=[0.0],
        )
        model = FakeModel(results=[types.SimpleNamespace(boxes=boxes, names={0: "maize_plant"})])
        modules, _ = self.fake_pillow()

        with patch.dict(sys.modules, modules), self.assertRaisesRegex(
            UltralyticsAdapterError, "exceeds frame bounds"
        ):
            adapter(model).predict(frame(), run_id="out-of-bounds")

    def test_rejects_mutable_or_malformed_pixel_payload(self):
        instance = adapter()
        modules, _ = self.fake_pillow()

        with patch.dict(sys.modules, modules), self.assertRaisesRegex(
            ValueError, "immutable bytes"
        ):
            instance.predict(frame(pixels=bytearray(600)), run_id="mutable")

        with patch.dict(sys.modules, modules), self.assertRaisesRegex(
            ValueError, "buffer length"
        ):
            instance.predict(frame(pixels=b"short"), run_id="short")

    def test_rejects_invalid_configuration(self):
        for kwargs in (
            {"confidence": float("nan")},
            {"iou": 1.1},
            {"imgsz": 0},
            {"max_det": True},
            {"model_name": " "},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                adapter(**kwargs)

    def test_backend_errors_are_wrapped_without_leaking_runtime_objects(self):
        class BrokenModel:
            def predict(self, **kwargs):
                raise OSError("synthetic failure")

        modules, _ = self.fake_pillow()
        with patch.dict(sys.modules, modules), self.assertRaisesRegex(
            UltralyticsAdapterError, "inference failed: OSError"
        ):
            adapter(BrokenModel()).predict(frame(), run_id="broken")


if __name__ == "__main__":
    unittest.main()
