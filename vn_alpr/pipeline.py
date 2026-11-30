"""Ghép các bước: tìm biển -> theo dõi -> đọc chữ -> bỏ phiếu -> vẽ."""
from dataclasses import dataclass

import cv2
import numpy as np

from vn_alpr import plate_format
from vn_alpr.voting import PlateVoter


@dataclass
class PlateResult:
    track_id: int | None
    box: tuple[int, int, int, int]
    text: str | None  # dạng hiển thị, None khi chưa đủ phiếu


def crop_with_padding(frame: np.ndarray, box, pad: float = 0.1) -> np.ndarray:
    """Cắt biển, nới mỗi phía pad (tỉ lệ cạnh) để không mất ký tự sát mép; kẹp trong khung ảnh."""
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = box
    px, py = int((x2 - x1) * pad), int((y2 - y1) * pad)
    x1, y1 = max(0, x1 - px), max(0, y1 - py)
    x2, y2 = min(w, x2 + px), min(h, y2 + py)
    return frame[y1:y2, x1:x2]


class Pipeline:
    def __init__(self, detector, reader, voter: PlateVoter | None = None, min_plate_width: int = 20):
        """min_plate_width: biển hẹp hơn (pixel) thì không đọc, vì quá nhỏ OCR chỉ đoán bừa."""
        self.detector = detector
        self.reader = reader
        self.voter = voter or PlateVoter()
        self.min_plate_width = min_plate_width

    def process(self, frame: np.ndarray, frame_idx: int) -> list[PlateResult]:
        results = []
        for det in self.detector.track(frame):
            x1, _, x2, _ = det.box
            if det.track_id is not None and x2 - x1 >= self.min_plate_width:
                crop = crop_with_padding(frame, det.box)
                if crop.size:
                    text, score = self.reader.read(crop)
                    self.voter.add(det.track_id, text, score, frame_idx)
            best = self.voter.result(det.track_id) if det.track_id is not None else None
            results.append(PlateResult(det.track_id, det.box,
                                       plate_format.format_display(best) if best else None))
        self.voter.prune(frame_idx)
        return results


def draw(frame: np.ndarray, results: list[PlateResult]) -> np.ndarray:
    """Vẽ khung biển: xanh lá khi đã có kết quả, vàng khi đang đọc."""
    for r in results:
        x1, y1, x2, y2 = r.box
        color = (0, 255, 0) if r.text else (0, 255, 255)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        label = r.text or (f"#{r.track_id} ..." if r.track_id is not None else "...")
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        ty = max(th + 4, y1 - 4)
        cv2.rectangle(frame, (x1, ty - th - 4), (x1 + tw + 4, ty + 2), color, -1)
        cv2.putText(frame, label, (x1 + 2, ty - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    return frame
