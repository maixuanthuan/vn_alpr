# CONTEXT — vn_alpr
Cập nhật: 2026-11-30 · Nhánh: main · đồng bộ github/main (ab3432b)
Phần A đọc mỗi phiên; phần B tra khi cần. Ghi HIỆN TẠI, không ghi lịch sử. Dưới 150 dòng.

## A. ĐỌC MỖI PHIÊN
### Hệ này là gì
- Nhận dạng biển số xe trên đường, phục vụ nhà giám sát giao thông.
- Vào: video quay sẵn (hiện tại), camera RTSP (sau này, chắc chắn).
- Ra: chuỗi biển số vẽ lên video. Chưa lưu, chưa nối hệ nào.
- Phạm vi: giao thông ban ngày bình thường, có biển bị che. Ngoài phạm vi: ban đêm, mưa.
- Giai đoạn: demo, sau lên production.

### Tiêu chí xong (bằng số)
- Tỉ lệ bắt xe (xe đọc được biển / tổng xe): ĐIỀN
- Tỉ lệ đọc đúng (đúng mọi ký tự / số biển đọc được): ĐIỀN
- FPS tối thiểu trên máy dev: ĐIỀN
- Chạy liên tục không chết (khi sang RTSP): ĐIỀN
- Video mẫu dùng để đo: ĐIỀN (cần đáp án, xem việc #3)

### Đang ở đây
- Demo đủ 4 bước chạy trên GPU (env CUDA 12.1); 29 test xanh, đều dùng model giả.
- Đã chạy trên video giả (đọc đúng) và 31 ảnh camera thật: ~23/30 biển đọc đúng (ƯỚC LƯỢNG bằng mắt của Claude, Thuận chưa xác nhận).
- CHƯA chạy video thật: chưa có video (docs/tasks/2026-11-30_demo.md).

### Việc mở
| # | Việc | Cỡ (S/M/L/Sự cố) | Trạng thái | Chờ ai, hạn nào |
|---|---|---|---|---|
| 1 | Chọn bộ dữ liệu biển VN để train, kiểm giấy phép từng bộ | M | Chưa làm | — |
| 2 | Dựng bản demo 4 bước (tìm biển → theo dõi → đọc chữ → bỏ phiếu), vẽ lên video | L | Chạy được trên video giả, chưa có video thật | Thuận: bỏ video vào data/videos/ |
| 3 | Gán đáp án tay 1 đoạn 2–3 phút + script so tự động. Làm TRƯỚC lần tinh chỉnh đầu | S | Chưa làm | — |
| 4 | Hỏi nhà giám sát chỉ tiêu bằng số (điền mục Tiêu chí xong) | S | Chưa hỏi | Thuận hỏi nhà giám sát, hạn: ĐIỀN |
| 5 | Giấy phép AGPL của Ultralytics: mua giấy phép hay đổi model Apache. Bắt buộc trước khi lên production | M | Chưa làm | Hỏi công ty về chính sách giấy phép |
| 7 | Máy chạy production, độ phân giải video, số camera mỗi máy. Kiểm driver máy đó chạy được CUDA 12.1 | S | Chưa biết | ĐIỀN |
| 8 | LD_LIBRARY_PATH của terminal trỏ vào env deepcv: vn_alpr đang ké cuDNN của deepcv. Tìm chỗ đặt (~/.bashrc hay activate.d của deepcv) | S | Đã rõ nguyên nhân, chưa sửa gốc, không gấp | Thuận kiểm ~/.bashrc |
| 9 | OCR hay đọc thừa ký tự (51G678990, 599.94). Đo lại sau bỏ phiếu trên video; còn lỗi thì fine-tune OCR | M | Chờ video | — |
| 10 | Góc camera: xe máy chạy về phía camera không có biển để đọc. Cần camera nhìn đuôi xe | S | Chưa hỏi | Thuận hỏi nhà giám sát |
| 11 | Ghi đáp án 31 ảnh (data/images/dap_an.csv) + script so tự động: thay ước lượng bằng số đo thật (bước đầu của #3) | S | Chưa làm | Thuận ghi đáp án |
Sự cố chưa rõ nguyên nhân ghi CHƯA RÕ NGUYÊN NHÂN, không xoá khi chưa rõ.

### Phiên tới làm gì
- Có video: chạy #2, đo bỏ phiếu sửa được bao nhiêu lỗi đọc (#9). Chưa có video: làm #11.

## B. TRA KHI CẦN
### Số đo hiện hành (giá trị · ngày · nguồn · cỡ mẫu)
- Máy dev: RTX A3000 Laptop 6 GB VRAM, 16 nhân CPU, 30 GB RAM · 2026-11-30 · nvidia-smi, nproc, free -h
- Model (tải 2026-11-30, tools/download_models.py): models/vn-lp-y26/best.pt sha256=5f5095ecde08c4c1 (1 lớp: license_plate) · cct_s_v2_global.onnx sha256=384bbbd2cea3ef54 · config sha256=0335c74a305173bb (có 'Vietnam' trong plate_regions, tối đa 10 ký tự)
- Env: Python 3.11.18, torch 2.5.1+cu121 (CUDA 12.1, cuDNN 9.1), onnxruntime-gpu 1.22.0 · 2026-11-30
- OCR: CUDA 1,76 ms/biển, CPU 9,19 ms/biển · 2026-11-30 · ảnh 60x200 ngẫu nhiên, 300 lần, A3000
- OCR đọc đúng biển giả 1 dòng "30A12345" và 2 dòng "29H112345" (putText, ảnh sạch, KHÔNG đại diện biển thật) · 2026-11-30
- Demo trên video giả 1280x720, 100 khung, 1 biển: 38,3 FPS (gồm khởi động; KHÔNG phải FPS thật, video thật nhiều xe sẽ chậm hơn) · 2026-11-30, CUDA 12.1
- Ảnh camera thật (data/images, 31 ảnh, đa số 2048x1080, có ảnh trùng) · 2026-11-30 · tools/run_images.py conf 0.25, đánh giá bằng mắt của Claude (ƯỚC LƯỢNG, Thuận chưa xác nhận):
  33 khung tìm được = 30 biển thật + 3 nhận nhầm chữ/logo chèn trên video (định dạng VN loại được cả 3).
  Trong 30 biển thật: ~23 đọc đúng, 4 đọc sai (3 trong số đó vẫn đúng định dạng nên hiện xanh), 3 không đọc ra (biển rộng ≤ ~55 px).
  8 ảnh không tìm được biển: 4 ảnh ban đêm (đèn pha chói), 4 ảnh ban ngày xe máy chạy về phía camera (xe máy VN không có biển trước) hoặc ở quá xa.
- Video mẫu: khoảng 25–30 FPS (Thuận cho biết, chưa đo bằng lệnh), độ phân giải ĐIỀN

### Lệnh hay dùng
- `conda activate vn_alpr`
- `python tools/download_models.py`
- `python tools/run_demo.py --source data/videos/<file>.mp4 --show`
- `python tools/run_images.py` (ảnh trong data/images → out/images)
- `python -m pytest tests/ -q`
