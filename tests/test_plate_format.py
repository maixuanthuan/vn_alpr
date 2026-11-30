import pytest

from vn_alpr import plate_format as pf


@pytest.mark.parametrize("raw, expected", [
    ("30A-123.45", "30A12345"),     # ô tô 5 số
    ("51G-1234", "51G1234"),        # ô tô 4 số
    ("29LD-123.45", "29LD12345"),   # seri 2 chữ
    ("29-H1 123.45", "29H112345"),  # xe máy 2 dòng, OCR nối thành một chuỗi
    ("  30a 123 45 ", "30A12345"),  # chữ thường, khoảng trắng
])
def test_clean_bien_hop_le(raw, expected):
    """Tình huống: OCR trả các kiểu viết khác nhau của cùng một biển hợp lệ.
    Giả lập: chuỗi viết tay, không có OCR thật.
    Đỏ thì hỏng: cùng một biển ra nhiều khoá khác nhau, phiếu bị chia nhỏ, không xe nào đủ phiếu."""
    assert pf.clean(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("3OA12345", "30A12345"),  # O ở chỗ số tỉnh
    ("308-12345", "30B12345"), # 8 ở chỗ chữ seri
    ("30A1234S", "30A12345"),  # S ở phần đuôi số
])
def test_clean_sua_nham_chu_so_theo_vi_tri(raw, expected):
    """Tình huống: OCR nhầm O/0, B/8, S/5 (lỗi hay gặp nhất với biển số).
    Giả lập: chuỗi viết tay mô phỏng lỗi nhầm.
    Đỏ thì hỏng: biển đọc gần đúng bị loại hẳn hoặc thành khoá sai."""
    assert pf.clean(raw) == expected


@pytest.mark.parametrize("raw", ["", "ABC", "12345678", "30A12", "30A1234567", "HELLO WORLD"])
def test_clean_loai_chuoi_khong_phai_bien(raw):
    """Tình huống: OCR đọc nhầm biển quảng cáo, chữ trên xe, hoặc biển bị che gần hết.
    Giả lập: chuỗi rác viết tay.
    Đỏ thì hỏng: chuỗi rác được bỏ phiếu và hiện lên video như biển thật."""
    assert pf.clean(raw) is None


@pytest.mark.parametrize("compact, shown", [
    ("30A12345", "30A-123.45"),
    ("51G1234", "51G-1234"),
    ("29H112345", "29H1-123.45"),
    ("rac", "rac"),
])
def test_format_display(compact, shown):
    """Tình huống: hiện biển lên video cho người xem đọc.
    Giả lập: khoá dạng gọn viết tay.
    Đỏ thì hỏng: chữ hiện trên video sai định dạng quen thuộc, người kiểm khó so."""
    assert pf.format_display(compact) == shown
