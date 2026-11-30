import pathlib
import sys

# Cho phép "import vn_alpr" khi chạy pytest từ thư mục gốc mà chưa pip install gói
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
