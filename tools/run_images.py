"""Chạy tìm biển + đọc chữ trên một thư mục ảnh rời (không theo dõi, không bỏ phiếu).

  python tools/run_images.py                      # đọc data/images/, ghi out/images/
  python tools/run_images.py --input <thư mục> --conf 0.1

Ghi ra:
  out/images/<tên ảnh>     : ảnh gốc có vẽ khung biển + chuỗi đọc được
                             xanh lá = đúng định dạng biển VN, đỏ = OCR ra chuỗi không giống biển VN
  out/images/_tong_hop_NN.jpg : lưới các biển cắt ra (phóng to) kèm chuỗi đọc, để xem nhanh
  out/images/ket_qua.csv   : mỗi biển một dòng
Mỗi ảnh chỉ đọc 1 lần nên kết quả KÉM hơn video (video có bỏ phiếu qua nhiều khung).
"""
import argparse
import csv
import logging
import pathlib
import sys

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from vn_alpr import plate_format  # noqa: E402
from vn_alpr.detector import PlateDetector  # noqa: E402
from vn_alpr.ocr import PlateReader  # noqa: E402
from vn_alpr.pipeline import crop_with_padding  # noqa: E402

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
TILE_W, TILE_H, COLS, ROWS = 320, 160, 4, 6  # mỗi trang tổng hợp 24 biển


def label(img, text, x, y, color):
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
    y = max(th + 6, y)
    cv2.rectangle(img, (x, y - th - 6), (x + tw + 6, y + 2), color, -1)
    cv2.putText(img, text, (x + 3, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)


def make_tile(crop, raw, clean, score):
    tile = np.full((TILE_H, TILE_W, 3), 40, np.uint8)
    h, w = crop.shape[:2]
    s = min((TILE_W - 10) / w, (TILE_H - 50) / h)
    c = cv2.resize(crop, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_CUBIC)
    tile[5:5 + c.shape[0], 5:5 + c.shape[1]] = c
    color = (0, 200, 0) if clean else (0, 0, 230)
    text = f"{plate_format.format_display(clean) if clean else raw or '(rong)'}  {score:.2f}"
    cv2.putText(tile, text, (6, TILE_H - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)
    return tile


def save_sheets(tiles, out_dir):
    per = COLS * ROWS
    paths = []
    for k in range(0, len(tiles), per):
        chunk = tiles[k:k + per]
        sheet = np.full((ROWS * TILE_H, COLS * TILE_W, 3), 0, np.uint8)
        for i, t in enumerate(chunk):
            r, c = divmod(i, COLS)
            sheet[r * TILE_H:(r + 1) * TILE_H, c * TILE_W:(c + 1) * TILE_W] = t
        used_rows = (len(chunk) + COLS - 1) // COLS
        p = out_dir / f"_tong_hop_{k // per + 1:02d}.jpg"
        cv2.imwrite(str(p), sheet[:used_rows * TILE_H])
        paths.append(p)
    return paths


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--input", default=str(ROOT / "data/images"))
    p.add_argument("--out", default=str(ROOT / "out/images"))
    p.add_argument("--weights", default=str(ROOT / "models/vn-lp-y26/best.pt"))
    p.add_argument("--ocr-dir", default=str(ROOT / "models/ocr"))
    p.add_argument("--conf", type=float, default=0.25)
    a = p.parse_args(argv)

    files = sorted(f for f in pathlib.Path(a.input).rglob("*") if f.suffix.lower() in IMG_EXT)
    if not files:
        sys.exit(f"Không thấy ảnh nào trong {a.input}")
    out_dir = pathlib.Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    det = PlateDetector(a.weights, conf=a.conf)
    reader = PlateReader(model_dir=a.ocr_dir)
    logging.info("OCR chạy trên: %s · %d ảnh", reader.provider, len(files))

    rows, tiles, n_with_plate = [], [], 0
    for f in files:
        img = cv2.imread(str(f))
        if img is None:
            logging.warning("Không đọc được ảnh: %s", f)
            continue
        dets = det.detect(img)
        n_with_plate += bool(dets)
        vis = img.copy()
        for d in dets:
            crop = crop_with_padding(img, d.box)
            raw, score = reader.read(crop) if crop.size else ("", 0.0)
            clean = plate_format.clean(raw)
            x1, y1, x2, y2 = d.box
            color = (0, 255, 0) if clean else (0, 0, 255)
            cv2.rectangle(vis, (x1, y1), (x2, y2), color, 2)
            label(vis, plate_format.format_display(clean) if clean else (raw or "?"), x1, y1 - 4, color)
            tiles.append(make_tile(crop, raw, clean, score))
            rows.append({"anh": f.name, "x1": x1, "y1": y1, "x2": x2, "y2": y2, "rong_px": x2 - x1,
                         "det_conf": round(d.conf, 3), "ocr_tho": raw, "bien": clean or "",
                         "ocr_score": round(score, 3)})
        cv2.imwrite(str(out_dir / f.name), vis)

    with open(out_dir / "ket_qua.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["anh"])
        w.writeheader()
        w.writerows(rows)
    sheets = save_sheets(tiles, out_dir) if tiles else []
    n_valid = sum(1 for r in rows if r["bien"])
    logging.info("Ảnh: %d · ảnh có biển: %d · biển tìm được: %d · đúng định dạng VN: %d",
                 len(files), n_with_plate, len(rows), n_valid)
    for s in sheets:
        print("tong hop:", s)


if __name__ == "__main__":
    main()
