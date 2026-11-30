"""Tải model về thư mục models/ của dự án (chạy một lần, Thuận tự chạy).

  python tools/download_models.py

Tải:
  - models/vn-lp-y26/best.pt : phát hiện biển VN (Hugging Face Cuonglam/vn-lp-y26, nhãn MIT)
  - models/ocr/cct-s-v2-global-model/ : OCR fast-plate-ocr (ONNX, GitHub ankandrew/cnn-ocr-lp)
In SHA-256 từng file để ghi vào CONTEXT.md: sau này biết đang chạy đúng bản nào.

Lưu ý an toàn: best.pt là pickle của người lạ, nạp vào là có thể chạy code trong đó.
Chỉ nạp trong env vn_alpr.
"""
import hashlib
import pathlib

from fast_plate_ocr.inference import hub
from huggingface_hub import hf_hub_download

ROOT = pathlib.Path(__file__).resolve().parents[1]
DET_REPO, DET_FILE = "Cuonglam/vn-lp-y26", "best.pt"
OCR_MODEL = "cct-s-v2-global-model"


def sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    det = pathlib.Path(hf_hub_download(DET_REPO, DET_FILE, local_dir=ROOT / "models/vn-lp-y26"))
    onnx, cfg = hub.download_model(OCR_MODEL, save_directory=ROOT / "models/ocr" / OCR_MODEL)
    for p in (det, pathlib.Path(onnx), pathlib.Path(cfg)):
        print(f"{p.relative_to(ROOT)}  {p.stat().st_size / 1e6:.1f} MB  sha256={sha256(p)[:16]}")


if __name__ == "__main__":
    main()
