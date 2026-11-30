"""Bỏ phiếu theo mã xe: mỗi xe được đọc nhiều khung, chọn chuỗi được đọc nhiều nhất.

Vì sao: biển bị che hoặc mờ ở vài khung thì OCR đọc sai ở khung đó; các khung
khác đọc đúng sẽ thắng phiếu.
"""
from collections import Counter
from dataclasses import dataclass, field

from vn_alpr import plate_format


@dataclass
class _Track:
    votes: Counter = field(default_factory=Counter)
    n_reads: int = 0
    last_seen: int = 0


class PlateVoter:
    def __init__(self, min_votes: int = 3, max_age: int = 150):
        """min_votes: số lần đọc hợp lệ tối thiểu mới công bố kết quả.
        max_age: số khung không thấy xe thì quên xe đó (150 khung ~ 5-6 giây ở 25-30 FPS).
        """
        self.min_votes = min_votes
        self.max_age = max_age
        self._tracks: dict[int, _Track] = {}

    def add(self, track_id: int, raw_text: str, score: float = 1.0, frame_idx: int = 0) -> None:
        t = self._tracks.setdefault(track_id, _Track())
        t.last_seen = frame_idx
        compact = plate_format.clean(raw_text)
        if compact is None:  # không giống biển VN thì không cho bỏ phiếu
            return
        t.votes[compact] += score
        t.n_reads += 1

    def result(self, track_id: int) -> str | None:
        """Chuỗi dạng gọn thắng phiếu, hoặc None khi chưa đủ số lần đọc hợp lệ."""
        t = self._tracks.get(track_id)
        if t is None or t.n_reads < self.min_votes:
            return None
        return t.votes.most_common(1)[0][0]

    def prune(self, frame_idx: int) -> None:
        """Quên các xe đã mất dạng quá max_age khung, để bộ nhớ không phình khi chạy RTSP lâu."""
        old = [k for k, t in self._tracks.items() if frame_idx - t.last_seen > self.max_age]
        for k in old:
            del self._tracks[k]

    def __len__(self) -> int:
        return len(self._tracks)
