# CONTEXT — vn_alpr
Cập nhật: 2026-11-30 · Nhánh: main (chưa git init)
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
- Đã dựng xong code demo đủ 4 bước + tools/run_demo.py; 28 test xanh (đều dùng model giả).
- CHƯA chạy trên video thật, CHƯA nạp model thật: chưa có video, model chưa tải (docs/tasks/2026-11-30_demo.md).

### Việc mở
| # | Việc | Cỡ (S/M/L/Sự cố) | Trạng thái | Chờ ai, hạn nào |
|---|---|---|---|---|
| 1 | Chọn bộ dữ liệu biển VN để train, kiểm giấy phép từng bộ | M | Chưa làm | — |
| 2 | Dựng bản demo 4 bước (tìm biển → theo dõi → đọc chữ → bỏ phiếu), vẽ lên video | L | Code xong, chưa chạy thật | Thuận: tải model + bỏ video vào data/videos/ |
| 3 | Gán đáp án tay 1 đoạn 2–3 phút + script so tự động. Làm TRƯỚC lần tinh chỉnh đầu | S | Chưa làm | — |
| 4 | Hỏi nhà giám sát chỉ tiêu bằng số (điền mục Tiêu chí xong) | S | Chưa hỏi | Thuận hỏi nhà giám sát, hạn: ĐIỀN |
| 5 | Giấy phép AGPL của Ultralytics: mua giấy phép hay đổi model Apache. Bắt buộc trước khi lên production | M | Chưa làm | Hỏi công ty về chính sách giấy phép |
| 6 | Tạo repo GitHub cá nhân `vn_alpr` (env và git init đã xong) | S | Chưa làm | Thuận |
| 7 | Máy chạy production, độ phân giải video, số camera mỗi máy | S | Chưa biết | ĐIỀN |
Sự cố chưa rõ nguyên nhân ghi CHƯA RÕ NGUYÊN NHÂN, không xoá khi chưa rõ.

### Phiên tới làm gì
- Chạy demo trên video thật (#2), xem bằng mắt theo mục "Phải thấy gì" trong docs/tasks/2026-11-30_demo.md. Tùy kết quả mới quyết có train hay không (#1).

## B. TRA KHI CẦN
### Số đo hiện hành (giá trị · ngày · nguồn · cỡ mẫu)
- Máy dev: RTX A3000 Laptop 6 GB VRAM, 16 nhân CPU, 30 GB RAM · 2026-11-30 · nvidia-smi, nproc, free -h
- Video mẫu: khoảng 25–30 FPS (Thuận cho biết, chưa đo bằng lệnh), độ phân giải ĐIỀN

### Lệnh hay dùng
- `conda activate vn_alpr`
- `python tools/download_models.py`
- `python tools/run_demo.py --source data/videos/<file>.mp4 --show`
- `python -m pytest tests/ -q`
