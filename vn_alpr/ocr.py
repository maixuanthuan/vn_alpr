"""Đọc chữ trên ảnh biển đã cắt (fast-plate-ocr, ONNX)."""
import pathlib

import cv2
import numpy as np


class PlateReader:
    def __init__(self, model_name: str = "cct-s-v2-global-model", device: str = "auto",
                 model_dir: str | None = None):
        """model_dir: thư mục chứa model trong dự án (models/ocr). Bỏ trống thì thư viện
        tự tải về ~/.cache/fast-plate-ocr, tức là ra ngoài thư mục dự án."""
        from fast_plate_ocr import LicensePlateRecognizer

        if model_dir:
            from fast_plate_ocr.inference import hub

            onnx_path, cfg_path = hub.download_model(model_name, save_directory=pathlib.Path(model_dir) / model_name)
            self.model = LicensePlateRecognizer(device=device, onnx_model_path=onnx_path,
                                                plate_config_path=cfg_path)
        else:
            self.model = LicensePlateRecognizer(model_name, device=device)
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
