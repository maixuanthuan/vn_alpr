# DESIGN — vn_alpr
Trạng thái: ĐỀ XUẤT, chưa chốt, chưa có số đo. Chốt phần nào thì ghi vào DECISIONS.md.

## Luồng xử lý
```
nguồn video (file | RTSP) → [1] tìm biển → [2] theo dõi qua các khung → [3] đọc chữ → [4] bỏ phiếu → vẽ lên video
```

| Bước | Đề xuất | Vì sao | Cái giá |
|---|---|---|---|
| Nguồn video | Lớp riêng, cùng giao diện cho file và RTSP | Đổi nguồn không phải sửa phần nhận dạng; RTSP có rớt khung, rớt kết nối | Thêm một lớp trừu tượng |
| 1. Tìm biển | YOLO bản nhỏ (n/s), tìm thẳng biển, không tìm xe trước | Một model thay vì hai; 6 GB VRAM dư sức | Cần ảnh gán nhãn biển VN |
| 2. Theo dõi | ByteTrack | Gán mã cho mỗi xe để nhìn biển qua nhiều khung | Thêm thành phần cần chỉnh |
| 3. Đọc chữ | OCR nhỏ chuyên biển số, đọc được cả biển 1 dòng và 2 dòng | OCR tổng quát hay sai với biển 2 dòng | Có thể phải tự train |
| 4. Bỏ phiếu | Mỗi mã xe chọn chuỗi xuất hiện nhiều nhất + kiểm định dạng biển VN | Xử lý biển bị che: khung này che, khung khác thấy | Kết quả trễ vài khung |

## Rủi ro đã biết
- Ultralytics dùng giấy phép AGPL-3.0. Demo dùng được; trước production phải mua giấy phép hoặc đổi model Apache (YOLOX, PP-YOLOE). Việc mở #5.
- Chưa có đáp án nên chưa đo được độ chính xác. Việc mở #3.

## Câu hỏi còn mở
- Độ phân giải video, máy chạy production, số camera mỗi máy.
- Có cần xử lý mọi khung không, hay bỏ bớt khung để kịp thời gian thực mà vẫn không sót xe? Cần đo.
