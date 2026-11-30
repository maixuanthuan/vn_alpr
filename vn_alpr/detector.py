"""Tìm biển số + theo dõi qua các khung (YOLO của Ultralytics + ByteTrack)."""
from dataclasses import dataclass


@dataclass
class Detection:
    track_id: int | None  # None khi tracker chưa gán mã (khung đầu, hoặc độ tin thấp)
    box: tuple[int, int, int, int]  # x1, y1, x2, y2 theo pixel của khung gốc
    conf: float


class PlateDetector:
    def __init__(self, weights: str, conf: float = 0.25, device: str | None = None,
                 tracker: str = "bytetrack.yaml"):
        import os

        # Ultralytics thiếu gói thì tự chạy pip install giữa lúc chạy (2026-11-30 nó tự cài 'lap').
        # Tắt đi: env chỉ đổi khi người cài, theo requirements.txt.
        os.environ.setdefault("YOLO_AUTOINSTALL", "false")
        from ultralytics import YOLO  # nhập muộn: test không cần model thì không phải nạp torch

        self.model = YOLO(weights)
        self.conf = conf
        self.device = device
        self.tracker = tracker

    def detect(self, frame) -> list[Detection]:
        """Tìm biển trên một ảnh rời, không theo dõi (dùng cho ảnh tĩnh)."""
        r = self.model.predict(frame, conf=self.conf, device=self.device, verbose=False)[0]
        if r.boxes is None or len(r.boxes) == 0:
            return []
        return [Detection(None, tuple(b), c) for b, c in zip(r.boxes.xyxy.int().tolist(), r.boxes.conf.tolist())]

    def track(self, frame) -> list[Detection]:
        # persist=True: giữ trạng thái tracker giữa các lần gọi, mỗi lần gọi là một khung
        r = self.model.track(frame, persist=True, conf=self.conf, tracker=self.tracker,
                             device=self.device, verbose=False)[0]
        boxes = r.boxes
        if boxes is None or len(boxes) == 0:
            return []
        ids = boxes.id.int().tolist() if boxes.id is not None else [None] * len(boxes)
        xyxy = boxes.xyxy.int().tolist()
        confs = boxes.conf.tolist()
        return [Detection(i, tuple(b), c) for i, b, c in zip(ids, xyxy, confs)]
