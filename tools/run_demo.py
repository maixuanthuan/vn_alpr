"""Chạy demo nhận dạng biển số trên một video (file hoặc RTSP), vẽ kết quả lên video.

Ví dụ:
  python tools/run_demo.py --source data/videos/mau1.mp4
  python tools/run_demo.py --source data/videos/mau1.mp4 --show --no-save
"""
import argparse
import logging
import os
import pathlib
import sys
import time

import cv2

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from vn_alpr.detector import PlateDetector  # noqa: E402
from vn_alpr.ocr import PlateReader  # noqa: E402
from vn_alpr.pipeline import Pipeline, draw  # noqa: E402
from vn_alpr.video_source import VideoSource  # noqa: E402
from vn_alpr.voting import PlateVoter  # noqa: E402


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", required=True, help="đường dẫn video hoặc rtsp://...")
    p.add_argument("--weights", default=str(ROOT / "models/vn-lp-y26/best.pt"))
    p.add_argument("--ocr-model", default="cct-s-v2-global-model")
    p.add_argument("--ocr-dir", default=str(ROOT / "models/ocr"), help="thư mục model OCR trong dự án")
    p.add_argument("--conf", type=float, default=0.25, help="ngưỡng tin cậy phát hiện biển")
    p.add_argument("--min-votes", type=int, default=3, help="số lần đọc hợp lệ tối thiểu mới hiện biển")
    p.add_argument("--out", default=None, help="file video kết quả (mặc định out/<tên>_demo.mp4)")
    p.add_argument("--no-save", action="store_true", help="không ghi video kết quả")
    p.add_argument("--show", action="store_true", help="hiện cửa sổ xem trực tiếp (q để thoát)")
    p.add_argument("--max-frames", type=int, default=0, help="dừng sau N khung (0 = hết video)")
    return p.parse_args(argv)


def warn_foreign_libs():
    """LD_LIBRARY_PATH trỏ vào env conda khác thì torch nạp nhầm cuDNN và chết ở khung đầu
    (gặp 2026-11-30: env deepcv có cuDNN 9.10, torch của vn_alpr cần 9.26)."""
    ours = os.path.dirname(os.path.dirname(sys.executable))
    for p in filter(None, os.environ.get("LD_LIBRARY_PATH", "").split(":")):
        if "/envs/" in p and not p.startswith(ours):
            logging.warning("LD_LIBRARY_PATH chứa thư viện của env khác: %s. GPU có thể lỗi cuDNN. "
                            "Mở terminal mới, chỉ 'conda activate vn_alpr'.", p)
            return


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    a = parse_args(argv)
    warn_foreign_libs()
    reader = PlateReader(a.ocr_model, model_dir=a.ocr_dir)
    logging.info("OCR chạy trên: %s", reader.provider)
    pipe = Pipeline(PlateDetector(a.weights, conf=a.conf), reader, PlateVoter(min_votes=a.min_votes))
    seen: dict[int, str] = {}  # mã xe -> biển, để in tổng kết cuối
    writer = None
    with VideoSource(a.source) as src:
        if not a.no_save:
            out = pathlib.Path(a.out or ROOT / "out" / f"{pathlib.Path(a.source).stem}_demo.mp4")
            out.parent.mkdir(parents=True, exist_ok=True)
            writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), src.fps, src.size)
        t0, n = time.perf_counter(), 0
        for n, frame in enumerate(src, start=1):
            results = pipe.process(frame, n)
            for r in results:
                if r.text and r.track_id is not None:
                    seen[r.track_id] = r.text
            draw(frame, results)
            if writer is not None:
                writer.write(frame)
            if a.show:
                cv2.imshow("vn_alpr", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            if a.max_frames and n >= a.max_frames:
                break
        elapsed = time.perf_counter() - t0
    if writer is not None:
        writer.release()
        logging.info("Đã ghi video kết quả: %s", out)
    if a.show:
        cv2.destroyAllWindows()
    logging.info("Xử lý %d khung trong %.1f s: %.1f FPS", n, elapsed, n / elapsed if elapsed else 0)
    logging.info("Số xe đọc được biển: %d", len(seen))
    for tid, text in sorted(seen.items()):
        print(f"  xe #{tid}: {text}")


if __name__ == "__main__":
    main()
