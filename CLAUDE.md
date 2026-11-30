# vn_alpr
Nhận dạng biển số xe trên đường từ video (sau này RTSP), vẽ chuỗi biển lên video. Trạng thái, việc mở: @CONTEXT.md
Vì sao hệ như vậy: DESIGN.md. Quyết định cũ và thứ đã bỏ: DECISIONS.md.

# Môi trường và lệnh kiểm
- Mở Claude Code từ terminal đã `conda activate vn_alpr`.
- Toàn bộ test: `python -m pytest tests/ -q` (29 test, ~0,2 giây; không cần model, không cần video).
- Tải model (Thuận tự chạy, Claude bị cấm ghi models/): `python tools/download_models.py`.
- Chạy demo: `python tools/run_demo.py --source data/videos/<file>.mp4 [--show]`.
- Báo xong phải kèm lệnh test đã chạy và dòng kết quả cuối.

# Bẫy: đọc code thì không thấy, sửa sai thì test vẫn có thể xanh
- OCR nhận ảnh numpy nhưng KHÔNG tự đổi màu: phải BGR→GRAY/RGB theo config model (vn_alpr/ocr.py, _prepare). Bỏ bước này test vẫn xanh vì test dùng OCR giả.
- Chuỗi 5 số đuôi không phân biệt được ô tô "30A-123.45" với xe máy cũ "29H1-2345" (vn_alpr/plate_format.py, format_display). Chỉ sai phần hiển thị, bỏ phiếu không sai.
- Env có cả opencv-python lẫn opencv-python-headless (headless do ultralytics kéo vào). Cài lại theo thứ tự khác thì cv2.imshow (--show) có thể hỏng. Kiểm: cv2.getBuildInformation() phải có GUI: QT5.
- LD_LIBRARY_PATH của terminal trỏ vào env deepcv: torch nạp cuDNN của deepcv thay vì của mình. Hiện chạy được vì cùng CUDA 12 (đo 2026-11-30), nhưng deepcv đổi là vn_alpr có thể chết "CUDNN_STATUS_SUBLIBRARY_LOADING_FAILED". tools/run_demo.py có cảnh báo (warn_foreign_libs). Claude chạy lệnh GPU thì thêm `env -u LD_LIBRARY_PATH`.
- Cài thêm gói thì phải giữ torch 2.5.1+cu121, nếu không pip sẽ nâng torch lên bản CUDA 13 (pip install -r requirements.txt đã ghim sẵn).
- OCR trên GPU cần ort.preload_dlls() (vn_alpr/ocr.py, __init__). Thiếu nó thì KHÔNG lỗi, chỉ lặng lẽ chạy CPU, chậm ~5 lần. Kiểm dòng log "OCR chạy trên: CUDAExecutionProvider".
- Ultralytics tự pip install gói thiếu giữa lúc chạy; đã tắt bằng YOLO_AUTOINSTALL=false (vn_alpr/detector.py).
- Test dùng detector và OCR giả. Toàn bộ test xanh KHÔNG có nghĩa là nhận dạng đúng trên video thật.
- Nhìn video bằng mắt không phát hiện được "đúng thêm 2, sai thêm 2". Trước khi tinh chỉnh phải có đáp án + script so (CONTEXT.md, việc mở #3).

# Quy ước
- Code chính nằm trong gói `vn_alpr/`; script chạy tay nằm trong `tools/`.
- Phần đọc nguồn video tách riêng, để đổi file sang RTSP mà không sửa phần nhận dạng.
- Test: docstring ba dòng (tình huống thật / phần giả lập / đỏ thì hỏng gì); test mới đỏ trên code cũ.
- Comment, log: tiếng Việt. Commit: nói "sửa gì, vì sao".

# Vùng cấm (deny rule trong .claude/settings.json giữ cứng)
- Không đọc: .env, certs/. Không chạy: docker, ssh, rsync, git push, script khởi động hay đẩy lên server.
- Không sửa models/ (trọng số model).
