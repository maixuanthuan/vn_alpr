"""Đọc chữ trên ảnh biển đã cắt (fast-plate-ocr, ONNX)."""
import pathlib

import cv2
import numpy as np


def select_providers(device: str) -> list[str]:
    """Chọn bộ chạy cho onnxruntime. Bỏ TensorRT: máy dev không cài, để vào chỉ sinh lỗi rồi tự lùi.

    Đo 2026-11-30 (A3000, 300 lần): CUDA 1,76 ms/biển (onnxruntime-gpu 1.22, CUDA 12.1), CPU 9,19 ms/biển.
    """
    if device == "cpu":
        return ["CPUExecutionProvider"]
    if device not in ("cuda", "auto"):
        raise ValueError(f"device phải là cpu/cuda/auto, nhận '{device}'")
    return ["CUDAExecutionProvider", "CPUExecutionProvider"]


class PlateReader:
    def __init__(self, model_name: str = "cct-s-v2-global-model", device: str = "auto",
                 model_dir: str | None = None):
        """model_dir: thư mục chứa model trong dự án (models/ocr). Bỏ trống thì thư viện
        tự tải về ~/.cache/fast-plate-ocr, tức là ra ngoài thư mục dự án."""
        import onnxruntime as ort
        from fast_plate_ocr import LicensePlateRecognizer

        providers = select_providers(device)
        if "CUDAExecutionProvider" in providers and hasattr(ort, "preload_dlls"):
            # onnxruntime không tự tìm thư viện CUDA do pip cài (nvidia-cublas, cudnn...):
            # thiếu dòng này thì báo "libcublasLt.so.*: cannot open shared object file"
            # rồi lặng lẽ chạy CPU, chậm hơn ~5 lần.
            ort.preload_dlls()
        if model_dir:
            from fast_plate_ocr.inference import hub

            onnx_path, cfg_path = hub.download_model(model_name, save_directory=pathlib.Path(model_dir) / model_name)
            self.model = LicensePlateRecognizer(providers=providers, onnx_model_path=onnx_path,
                                                plate_config_path=cfg_path)
        else:
            self.model = LicensePlateRecognizer(model_name, providers=providers)
        self.provider = self.model.model.get_providers()[0]  # bộ chạy thật sự, để log
        # Thư viện KHÔNG tự đổi màu ảnh numpy (fast_plate_ocr/core/process.py, resize_image);
        # ảnh OpenCV là BGR nên phải đổi đúng chế độ model được train.
        self.color_mode = self.model.config.image_color_mode

    def _prepare(self, crop_bgr: np.ndarray) -> np.ndarray:
        if self.color_mode == "grayscale":
            return cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)

    def read(self, crop_bgr: np.ndarray) -> tuple[str, float]:
        """Trả (chuỗi thô, độ tin trung bình các ký tự)."""
        pred = self.model.run_one(self._prepare(crop_bgr), return_confidence=True)
        score = float(np.mean(pred.char_probs)) if pred.char_probs is not None else 1.0
        return pred.plate, score
