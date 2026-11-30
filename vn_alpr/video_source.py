"""Nguồn video chung cho file và RTSP.

Phần nhận dạng chỉ thấy một iterator khung hình, nên đổi file -> RTSP không phải sửa gì.
Khác biệt: file hết khung là dừng; RTSP đọc hỏng thì thử mở lại.
"""
import logging
import time

import cv2

log = logging.getLogger(__name__)

STREAM_PREFIXES = ("rtsp://", "rtsps://", "rtmp://", "http://", "https://")


class VideoSource:
    def __init__(self, source: str, reconnect_attempts: int = 5, reconnect_delay: float = 2.0):
        self.source = str(source)
        self.is_stream = self.source.lower().startswith(STREAM_PREFIXES)
        self.reconnect_attempts = reconnect_attempts
        self.reconnect_delay = reconnect_delay
        self._cap = self._open()

    def _open(self) -> cv2.VideoCapture:
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            raise IOError(f"Không mở được nguồn video: {self.source}")
        return cap

    @property
    def fps(self) -> float:
        """FPS khai báo của nguồn; RTSP đôi khi báo 0 hoặc số vô lý thì dùng 25."""
        fps = self._cap.get(cv2.CAP_PROP_FPS)
        return fps if 1 <= fps <= 120 else 25.0

    @property
    def size(self) -> tuple[int, int]:
        return int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    def __iter__(self):
        while True:
            ok, frame = self._cap.read()
            if ok:
                yield frame
                continue
            if not self.is_stream or not self._reconnect():
                return

    def _reconnect(self) -> bool:
        self._cap.release()
        for i in range(1, self.reconnect_attempts + 1):
            log.warning("Mất luồng %s, thử mở lại lần %d/%d", self.source, i, self.reconnect_attempts)
            time.sleep(self.reconnect_delay)
            cap = cv2.VideoCapture(self.source)
            if cap.isOpened():
                self._cap = cap
                return True
        log.error("Bỏ cuộc sau %d lần mở lại %s", self.reconnect_attempts, self.source)
        return False

    def release(self) -> None:
        self._cap.release()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.release()
