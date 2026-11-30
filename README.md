# vn_alpr
Nhận dạng biển số xe Việt Nam trên đường từ video (sau này từ camera RTSP).

## Cài đặt
```bash
conda create -n vn_alpr python=3.11 -y
conda activate vn_alpr
pip install -r requirements.txt   # torch CUDA 12.1 lấy từ kho PyTorch (ghi trong file)
python tools/download_models.py   # tải model vào models/
```

## Chạy
ĐIỀN khi có bản demo.

## Test
```bash
python -m pytest tests/ -q
```
