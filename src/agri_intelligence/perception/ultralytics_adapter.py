"""Optional Ultralytics adapter for typed image-space detections.

The domain core remains independent of Ultralytics, Torch, and Pillow. This
adapter is imported explicitly by applications that install the optional
vision-yolo extra (and Pillow for ImageFrame decoding).
"""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
import hashlib
import math
from numbers import Real
from typing import Any

from .contracts import (
    BoundingBox2D,
    CoordinateSpace,
    DetectionPrediction,
    ImageFrame,
)


class UltralyticsAdapterError(RuntimeError):
    """Raised when the optional Ultralytics backend cannot produce valid output."""


def _to_list(value: Any) -> list[Any]:
    """Convert Torch/NumPy-like values to ordinary Python lists."""
    detach = getattr(value, "detach", None)
    if callable(detach):
        value = detach()
    cpu = getattr(value, "cpu", None)
    if callable(cpu):
        value = cpu()
    tolist = getattr(value, "tolist", None)
    if callable(tolist):
        value = tolist()
    if not isinstance(value, (list, tuple)):
        raise UltralyticsAdapterError("backend output is not a sequence")
    return list(value)


class UltralyticsYOLOAdapter:
    """Adapt one Ultralytics YOLO model to the backend-neutral PerceptionModel.

    Coordinates returned by Ultralytics are treated as XYXY pixels in the
    supplied ImageFrame. Out-of-frame boxes are rejected, never silently clipped.
    The caller supplies a stable run_id for every inference invocation.
    """

    backend = "ultralytics"

    def __init__(
        self,
        model: Any,
        *,
        model_name: str,
        model_version: str,
        class_id_map: Mapping[int, str] | None = None,
        confidence: float = 0.25,
        iou: float = 0.70,
        imgsz: int = 1024,
        max_det: int = 3000,
        device: int | str = 0,
        backend_version: str = "unknown",
    ) -> None:
        if model is None:
            raise ValueError("model is required")
        for name, value in (
            ("model_name", model_name),
            ("model_version", model_version),
            ("backend_version", backend_version),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        for name, value in (("confidence", confidence), ("iou", iou)):
            if (
                isinstance(value, bool)
                or not isinstance(value, Real)
                or not math.isfinite(float(value))
                or not 0 <= value <= 1
            ):
                raise ValueError(f"{name} must be finite and between 0 and 1")
        for name, value in (("imgsz", imgsz), ("max_det", max_det)):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if class_id_map is not None:
            if not isinstance(class_id_map, Mapping) or any(
                isinstance(key, bool)
                or not isinstance(key, int)
                or not isinstance(value, str)
                or not value.strip()
                for key, value in class_id_map.items()
            ):
                raise ValueError("class_id_map must map integer IDs to non-empty strings")

        self._model = model
        self.model_name = model_name
        self.model_version = model_version
        self.class_id_map = dict(class_id_map) if class_id_map is not None else None
        self.confidence = float(confidence)
        self.iou = float(iou)
        self.imgsz = imgsz
        self.max_det = max_det
        self.device = device
        self.backend_version = backend_version

    @classmethod
    def from_weights(
        cls,
        weights_path: str | Path,
        *,
        model_name: str | None = None,
        class_id_map: Mapping[int, str] | None = None,
        confidence: float = 0.25,
        iou: float = 0.70,
        imgsz: int = 1024,
        max_det: int = 3000,
        device: int | str = 0,
    ) -> "UltralyticsYOLOAdapter":
        """Load an existing checkpoint lazily and identify it by SHA-256."""
        path = Path(weights_path).expanduser()
        if path.is_symlink():
            raise ValueError("weights path must not be a symlink")
        try:
            path = path.resolve(strict=True)
        except OSError as exc:
            raise FileNotFoundError(f"weights file not found: {weights_path}") from exc
        if not path.is_file():
            raise ValueError("weights path must be a regular file")

        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        try:
            import ultralytics
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError(
                "Ultralytics is optional; install the vision-yolo extra"
            ) from exc

        model = YOLO(str(path))
        return cls(
            model,
            model_name=model_name or path.stem,
            model_version=f"sha256:{digest}",
            class_id_map=class_id_map,
            confidence=confidence,
            iou=iou,
            imgsz=imgsz,
            max_det=max_det,
            device=device,
            backend_version=getattr(ultralytics, "__version__", "unknown"),
        )

    def _class_name(self, class_index: int, names: Any) -> str:
        if self.class_id_map is not None:
            if class_index not in self.class_id_map:
                raise UltralyticsAdapterError(
                    f"class index {class_index} is absent from class_id_map"
                )
            return self.class_id_map[class_index]

        if isinstance(names, Mapping):
            value = names.get(class_index)
        elif isinstance(names, (list, tuple)) and 0 <= class_index < len(names):
            value = names[class_index]
        else:
            value = None
        if not isinstance(value, str) or not value.strip():
            raise UltralyticsAdapterError(
                f"class index {class_index} has no declared class name"
            )
        return value

    def predict(
        self,
        frame: ImageFrame,
        *,
        run_id: str,
    ) -> tuple[DetectionPrediction, ...]:
        """Run inference on immutable RGB uint8 bytes and return typed boxes."""
        if not isinstance(frame, ImageFrame):
            raise ValueError("frame must be an ImageFrame")
        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if frame.dtype != "uint8" or frame.channels != 3 or frame.color_space != "RGB":
            raise ValueError("Ultralytics adapter requires RGB uint8, three-channel frames")
        if not isinstance(frame.pixels, bytes):
            raise ValueError("frame pixels must be immutable bytes")
        if len(frame.pixels) != frame.width * frame.height * 3:
            raise ValueError("pixel buffer length does not match frame dimensions")

        try:
            from PIL import Image
        except ImportError as exc:
            raise RuntimeError(
                "Pillow is required by the Ultralytics adapter; install the image extra"
            ) from exc

        image = Image.frombytes("RGB", (frame.width, frame.height), frame.pixels)
        try:
            results = self._model.predict(
                source=image,
                conf=self.confidence,
                iou=self.iou,
                imgsz=self.imgsz,
                max_det=self.max_det,
                device=self.device,
                verbose=False,
            )
        except Exception as exc:
            raise UltralyticsAdapterError(
                f"Ultralytics inference failed: {type(exc).__name__}"
            ) from exc

        if not isinstance(results, (list, tuple)) or len(results) != 1:
            raise UltralyticsAdapterError(
                "single-frame inference must return exactly one result"
            )
        result = results[0]
        boxes = getattr(result, "boxes", None)
        if boxes is None:
            return ()

        xyxy = _to_list(getattr(boxes, "xyxy", None))
        scores = _to_list(getattr(boxes, "conf", None))
        classes = _to_list(getattr(boxes, "cls", None))
        if not (len(xyxy) == len(scores) == len(classes)):
            raise UltralyticsAdapterError("backend box, confidence, and class counts differ")

        names = getattr(result, "names", getattr(self._model, "names", None))
        predictions = []
        for index, (coordinates, score, class_value) in enumerate(
            zip(xyxy, scores, classes)
        ):
            if not isinstance(coordinates, (list, tuple)) or len(coordinates) != 4:
                raise UltralyticsAdapterError("each backend box must contain XYXY coordinates")
            if isinstance(class_value, bool) or not isinstance(class_value, Real):
                raise UltralyticsAdapterError("backend class index must be numeric")
            class_index = int(class_value)
            if float(class_index) != float(class_value):
                raise UltralyticsAdapterError("backend class index must be an integer")
            try:
                bbox = BoundingBox2D(
                    float(coordinates[0]),
                    float(coordinates[1]),
                    float(coordinates[2]),
                    float(coordinates[3]),
                    frame.frame_id,
                    frame.coordinate_space,
                )
                if (
                    bbox.x_min < 0
                    or bbox.y_min < 0
                    or bbox.x_max > frame.width
                    or bbox.y_max > frame.height
                ):
                    raise ValueError("box exceeds frame bounds")
                class_id = self._class_name(class_index, names)
                prediction = DetectionPrediction(
                    prediction_id=f"{run_id}:{frame.frame_id}:{index:06d}",
                    image_id=frame.image_id,
                    class_id=class_id,
                    score=float(score),
                    bbox=bbox,
                    model_name=self.model_name,
                    model_version=self.model_version,
                    run_id=run_id,
                    tile_id=frame.tile_id,
                )
            except (TypeError, ValueError) as exc:
                raise UltralyticsAdapterError(
                    f"invalid detection at output index {index}: {exc}"
                ) from exc
            predictions.append(prediction)

        return tuple(predictions)
