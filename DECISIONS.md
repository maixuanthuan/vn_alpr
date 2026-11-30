# DECISIONS — vn_alpr
Chỉ thêm, không sửa mục cũ. Mới nhất ở trên.

## 2026-11-30 — Dùng CUDA 12.1: torch 2.5.1+cu121, onnxruntime-gpu 1.22.0
- Lý do: Thuận chốt. Bản CUDA 12 chạy được trên nhiều driver và GPU cũ hơn (nghi V100 không chạy được CUDA 13, chưa kiểm tài liệu NVIDIA).
  Đo trên A3000 sau khi đổi: torch conv chạy trên GPU, OCR 1,76 ms/biển (bản CUDA 13.2 là 1,74 ms), demo video giả chạy trọn.
- Đã thử và bỏ: torch 2.15.0+cu132 + onnxruntime-gpu 1.32 (pip tự chọn khi cài ultralytics, không ai quyết; driver máy dev chỉ hỗ trợ CUDA 13.0).
- Mất: torch 2.5.1 là bản cuối build cho 12.1, sẽ không có bản mới hơn.
- Code: requirements.txt
- Xem lại khi: biết máy production (việc mở #7), hoặc ultralytics đòi torch mới hơn 2.5.1.

## 2026-11-30 — Phạm vi demo: ban ngày bình thường, có biển bị che; bỏ ban đêm và mưa
- Lý do: Thuận cần bản chạy được trước rồi mới tinh chỉnh; video mẫu hiện có không có ban đêm hay mưa.
- Đã thử và bỏ: —
- Code: chưa có
- Xem lại khi: nhà giám sát yêu cầu chạy ban đêm hoặc khi lên production.
