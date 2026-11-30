"""Chuẩn hoá và kiểm định dạng biển số Việt Nam.

Dạng gọn (không dấu, không cách) dùng làm khoá bỏ phiếu:
  ô tô 1 dòng : 30A12345  (hiển thị 30A-123.45), 30A1234 (30A-1234), 29LD12345
  xe máy 2 dòng: 29H112345 (hiển thị 29H1-123.45) -- OCR trả về một chuỗi liền.
Giới hạn đã biết: 5 số đuôi thì không phân biệt được ô tô "30A-123.45" với
xe máy cũ "29H1-2345" chỉ từ chuỗi; ảnh hưởng hiển thị, không ảnh hưởng bỏ phiếu.
"""
import re

# 2 số tỉnh + 1-2 chữ seri + 4-6 số (số thứ 6 là số seri của xe máy, vd H1)
PLATE_RE = re.compile(r"^(\d{2})([A-Z]{1,2})(\d{4,6})$")

# Nhầm lẫn OCR hay gặp: chữ đọc ra ở chỗ phải là số, và ngược lại
_TO_DIGIT = {"O": "0", "D": "0", "Q": "0", "I": "1", "L": "1", "Z": "2",
             "A": "4", "S": "5", "G": "6", "T": "7", "B": "8"}
_TO_LETTER = {"0": "D", "1": "T", "2": "Z", "4": "A", "5": "S", "6": "G", "8": "B"}


def normalize(raw: str) -> str:
    """Viết hoa, bỏ mọi ký tự không phải chữ/số (dấu -, ., khoảng trắng, ký tự đệm _)."""
    return re.sub(r"[^A-Z0-9]", "", (raw or "").upper())


def fix_confusions(compact: str) -> str:
    """Sửa nhầm chữ/số theo vị trí: 2 ký tự đầu là số, ký tự thứ 3 là chữ, phần đuôi là số.

    Ký tự thứ 4 giữ nguyên: có thể là chữ (seri 2 chữ, vd LD) hoặc số (xe máy, vd H1).
    """
    if len(compact) < 3:
        return compact
    chars = list(compact)
    for i in (0, 1):
        chars[i] = _TO_DIGIT.get(chars[i], chars[i])
    chars[2] = _TO_LETTER.get(chars[2], chars[2])
    for i in range(4, len(chars)):
        chars[i] = _TO_DIGIT.get(chars[i], chars[i])
    return "".join(chars)


def clean(raw: str) -> str | None:
    """Chuỗi OCR thô -> dạng gọn hợp lệ, hoặc None nếu không giống biển VN."""
    compact = fix_confusions(normalize(raw))
    return compact if PLATE_RE.match(compact) else None


def is_valid(compact: str) -> bool:
    return bool(PLATE_RE.match(compact or ""))


def format_display(compact: str) -> str:
    """Dạng gọn hợp lệ -> dạng dễ đọc. Chuỗi không hợp lệ trả lại nguyên văn."""
    m = PLATE_RE.match(compact or "")
    if not m:
        return compact
    province, series, digits = m.groups()
    if len(digits) == 6:  # xe máy: số đầu thuộc seri
        series, digits = series + digits[0], digits[1:]
    if len(digits) == 5:
        digits = f"{digits[:3]}.{digits[3:]}"
    return f"{province}{series}-{digits}"
