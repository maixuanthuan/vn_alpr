import cv2
import numpy as np
import pytest

from vn_alpr.video_source import VideoSource


def _make_video(path, n=10, size=(64, 48), fps=25):
    w = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
    for i in range(n):
        w.write(np.full((size[1], size[0], 3), i * 20, np.uint8))
    w.release()


def test_doc_du_khung_tu_file(tmp_path):
    """Tình huống: chạy demo trên video quay sẵn.
    Giả lập: video mp4 10 khung tự tạo bằng OpenCV.
    Đỏ thì hỏng: bỏ sót khung cuối, hoặc vòng lặp không dừng khi hết file."""
    p = tmp_path / "v.mp4"
    _make_video(p)
    with VideoSource(str(p)) as src:
        frames = list(src)
        assert not src.is_stream
        assert src.size == (64, 48)
        assert src.fps == pytest.approx(25, abs=1)
    assert len(frames) == 10


def test_file_khong_ton_tai_bao_loi_ro(tmp_path):
    """Tình huống: gõ sai đường dẫn video.
    Giả lập: đường dẫn không có thật.
    Đỏ thì hỏng: chương trình chạy "xong" với 0 khung mà không báo gì."""
    with pytest.raises(IOError):
        VideoSource(str(tmp_path / "khong_co.mp4"))


def test_nhan_dien_nguon_rtsp():
    """Tình huống: sau này đổi --source sang camera RTSP.
    Giả lập: chỉ kiểm phần nhận dạng chuỗi, không mở luồng thật.
    Đỏ thì hỏng: luồng RTSP rớt một lần là dừng hẳn, không thử mở lại."""
    from vn_alpr.video_source import STREAM_PREFIXES
    assert "rtsp://cam1:554/stream".startswith(STREAM_PREFIXES)
    assert not "data/videos/a.mp4".startswith(STREAM_PREFIXES)
