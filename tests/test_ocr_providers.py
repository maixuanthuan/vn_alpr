import pytest

from vn_alpr.ocr import select_providers


def test_khong_dung_tensorrt_va_luon_co_cpu_du_phong():
    """Tình huống: máy dev không cài TensorRT; onnxruntime mặc định thử TensorRT trước.
    Giả lập: chỉ kiểm danh sách providers, không nạp model.
    Đỏ thì hỏng: log đầy lỗi TensorRT mỗi lần chạy, hoặc không có CPU dự phòng khi GPU hỏng."""
    assert select_providers("auto") == ["CUDAExecutionProvider", "CPUExecutionProvider"]
    assert select_providers("cpu") == ["CPUExecutionProvider"]
    with pytest.raises(ValueError):
        select_providers("tensorrt")
