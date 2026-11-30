import numpy as np

from vn_alpr.detector import Detection
from vn_alpr.pipeline import Pipeline, crop_with_padding, draw
from vn_alpr.voting import PlateVoter


class FakeDetector:
    def __init__(self, dets):
        self.dets = dets

    def track(self, frame):
        return self.dets


class FakeReader:
    def __init__(self, texts):
        self.texts = list(texts)
        self.calls = 0

    def read(self, crop):
        self.calls += 1
        return self.texts.pop(0) if self.texts else "", 0.9


FRAME = np.zeros((480, 640, 3), np.uint8)


def test_luong_hien_bien_sau_khi_du_phieu():
    """Tình huống: một xe đi qua nhiều khung, có khung bị che.
    Giả lập: detector giả luôn thấy xe #5, OCR giả trả chuỗi viết sẵn; không cần model.
    Đỏ thì hỏng: các bước ghép sai, video không bao giờ hiện biển hoặc hiện biển đọc sai."""
    pipe = Pipeline(FakeDetector([Detection(5, (100, 100, 200, 140), 0.9)]),
                    FakeReader(["30A-123.45", "30A-1Z3.4", "30A-123.45", "30A-123.45"]),
                    PlateVoter(min_votes=3))
    shown = [pipe.process(FRAME, i)[0].text for i in range(4)]
    assert shown[:2] == [None, None]
    assert shown[3] == "30A-123.45"


def test_khong_doc_bien_qua_nho_hoac_chua_co_ma():
    """Tình huống: biển ở xa (vài pixel) hoặc tracker chưa gán mã cho xe.
    Giả lập: detector giả trả 1 biển hẹp 10 px và 1 biển không có mã.
    Đỏ thì hỏng: tốn thời gian OCR vào ảnh vô nghĩa, FPS tụt, phiếu rác."""
    reader = FakeReader(["30A-123.45"] * 5)
    pipe = Pipeline(FakeDetector([Detection(1, (0, 0, 10, 5), 0.9),
                                  Detection(None, (100, 100, 200, 140), 0.9)]), reader)
    res = pipe.process(FRAME, 0)
    assert reader.calls == 0
    assert len(res) == 2  # vẫn vẽ khung cho người xem thấy


def test_crop_kep_trong_anh_va_draw_khong_loi():
    """Tình huống: biển sát mép khung hình.
    Giả lập: hộp tràn ra ngoài ảnh.
    Đỏ thì hỏng: cắt ảnh lỗi chỉ số âm, ra ảnh rỗng hoặc ảnh lật."""
    crop = crop_with_padding(FRAME, (0, 0, 50, 20))
    assert crop.shape[:2] == (22, 55)
    from vn_alpr.pipeline import PlateResult
    out = draw(FRAME.copy(), [PlateResult(1, (0, 0, 50, 20), None), PlateResult(2, (300, 300, 400, 340), "30A-123.45")])
    assert out.any()
