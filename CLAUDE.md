# vn_alpr
Nhận dạng biển số xe trên đường từ video (sau này RTSP), vẽ chuỗi biển lên video. Trạng thái, việc mở: @CONTEXT.md
Vì sao hệ như vậy: DESIGN.md. Quyết định cũ và thứ đã bỏ: DECISIONS.md.

# Môi trường và lệnh kiểm
- Mở Claude Code từ terminal đã `conda activate vn_alpr`.
- Toàn bộ test: `python -m pytest tests/ -q` (ĐIỀN số test, thời gian khi có test đầu tiên).
- Báo xong phải kèm lệnh test đã chạy và dòng kết quả cuối.

# Bẫy: đọc code thì không thấy, sửa sai thì test vẫn có thể xanh
- Chưa có code. Điền lại khi có code chạy được (mỗi bẫy kèm file:dòng).
- Nhìn video bằng mắt không phát hiện được "đúng thêm 2, sai thêm 2". Trước khi tinh chỉnh phải có đáp án + script so (CONTEXT.md, việc mở #3).

# Quy ước
- Code chính nằm trong gói `vn_alpr/`; script chạy tay nằm trong `tools/`.
- Phần đọc nguồn video tách riêng, để đổi file sang RTSP mà không sửa phần nhận dạng.
- Test: docstring ba dòng (tình huống thật / phần giả lập / đỏ thì hỏng gì); test mới đỏ trên code cũ.
- Comment, log: tiếng Việt. Commit: nói "sửa gì, vì sao".

# Vùng cấm (deny rule trong .claude/settings.json giữ cứng)
- Không đọc: .env, certs/. Không chạy: docker, ssh, rsync, git push, script khởi động hay đẩy lên server.
- Không sửa models/ (trọng số model).
