from vn_alpr.voting import PlateVoter


def test_bo_phieu_thang_khi_vai_khung_doc_sai():
    """Tình huống: xe đi qua 6 khung, 2 khung biển bị che nên OCR đọc sai.
    Giả lập: chuỗi OCR viết tay, không có video.
    Đỏ thì hỏng: biển bị che làm kết quả cuối sai dù đa số khung đọc đúng."""
    v = PlateVoter(min_votes=3)
    for i, txt in enumerate(["30A-123.45", "30A-128.45", "30A-123.45", "30A-123.4", "30A-123.45", "30A-723.45"]):
        v.add(7, txt, 1.0, i)
    assert v.result(7) == "30A12345"


def test_chua_du_phieu_thi_chua_cong_bo():
    """Tình huống: xe vừa xuất hiện, mới đọc được 2 lần.
    Giả lập: 2 chuỗi viết tay.
    Đỏ thì hỏng: kết quả đọc một lần (dễ sai) hiện ngay lên video."""
    v = PlateVoter(min_votes=3)
    v.add(1, "30A-123.45", 1.0, 0)
    v.add(1, "30A-123.45", 1.0, 1)
    assert v.result(1) is None


def test_chuoi_rac_khong_duoc_tinh_phieu():
    """Tình huống: phần lớn khung OCR ra rác (biển mờ), chỉ 1 khung đọc ra biển hợp lệ.
    Giả lập: chuỗi viết tay.
    Đỏ thì hỏng: lần đọc rác được đếm vào min_votes, một lần đọc lẻ thành kết quả."""
    v = PlateVoter(min_votes=3)
    for i, txt in enumerate(["???", "AB", "30A-123.45", ""]):
        v.add(2, txt, 1.0, i)
    assert v.result(2) is None


def test_quen_xe_da_mat_dang():
    """Tình huống: chạy RTSP nhiều giờ, hàng nghìn xe đi qua.
    Giả lập: 2 xe, một xe mất dạng quá max_age khung.
    Đỏ thì hỏng: bộ nhớ phình mãi khi chạy liên tục."""
    v = PlateVoter(min_votes=1, max_age=10)
    v.add(1, "30A-123.45", 1.0, 0)
    v.add(2, "51G-1234", 1.0, 15)
    v.prune(20)
    assert v.result(1) is None and v.result(2) == "51G1234"
    assert len(v) == 1
