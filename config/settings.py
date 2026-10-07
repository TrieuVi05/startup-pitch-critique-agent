"""
Mô-đun cấu hình trung tâm cho ứng dụng IdeaCritic AI.

Chịu trách nhiệm:
- Nạp biến môi trường từ tệp `.env` thông qua `python-dotenv`.
- Khai báo các hằng số mô hình ngôn ngữ lớn (`gemini/gemini-3.5-flash-lite`) và cấu hình ứng dụng.
- Kiểm tra tính hợp lệ của khóa `GEMINI_API_KEY` trước khi gọi hệ thống đa tác tử.
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Tắt ghi nhận telemetry của OpenTelemetry để tránh cảnh báo ngoài ý muốn khi chạy cục bộ
os.environ.setdefault("OTEL_SDK_DISABLED", "true")

# Nạp biến môi trường từ tệp .env ở thư mục gốc dự án (ép chuẩn UTF-8 trên Windows)
load_dotenv(encoding="utf-8")

# ==============================================================================
# HẰNG SỐ CẤU HÌNH ỨNG DỤNG VÀ MÔ HÌNH AI
# ==============================================================================

APP_TITLE = "IdeaCritic AI - Thẩm định Ý tưởng Khởi nghiệp"

# Định danh mô hình Gemini theo chuẩn định tuyến của CrewAI (có thể ghi đè qua biến GEMINI_MODEL trong .env)
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini/gemini-3.5-flash-lite").strip() or "gemini/gemini-3.5-flash-lite"
DEFAULT_TEMPERATURE = 0.7

# Số lượng tin nhắn gần nhất được đưa vào ngữ cảnh cho các lượt hội thoại nối tiếp
MAX_HISTORY_MESSAGES = 6

# Các giá trị mẫu chưa hợp lệ thường gặp trong tệp .env.example
PLACEHOLDER_API_KEYS = {
    "",
    "your_gemini_api_key_here",
    "YOUR_GEMINI_API_KEY",
}


@dataclass(frozen=True)
class EnvironmentStatus:
    """Biểu diễn kết quả kiểm tra cấu hình môi trường hiện tại."""

    is_valid: bool
    api_key: str
    message: str


def get_gemini_api_key() -> str:
    """Đọc khóa `GEMINI_API_KEY` từ biến môi trường và loại bỏ khoảng trắng thừa."""
    return os.getenv("GEMINI_API_KEY", "").strip()


def is_api_key_configured(api_key: str | None = None) -> bool:
    """Kiểm tra khóa `GEMINI_API_KEY` đã được thiết lập bằng giá trị thực hay chưa."""
    resolved_key = get_gemini_api_key() if api_key is None else api_key.strip()
    return resolved_key not in PLACEHOLDER_API_KEYS


def validate_environment() -> EnvironmentStatus:
    """
    Thực hiện kiểm tra tổng quát cấu hình môi trường và trả về trạng thái kèm thông báo
    hướng dẫn rõ ràng bằng tiếng Việt cho tầng giao diện.
    """
    api_key = get_gemini_api_key()

    if not api_key:
        return EnvironmentStatus(
            is_valid=False,
            api_key="",
            message=(
                "Chưa tìm thấy biến môi trường `GEMINI_API_KEY`. Hãy sao chép tệp "
                "`.env.example` thành `.env` và điền khóa API từ Google AI Studio."
            ),
        )

    if api_key in PLACEHOLDER_API_KEYS:
        return EnvironmentStatus(
            is_valid=False,
            api_key="",
            message=(
                "Biến `GEMINI_API_KEY` vẫn đang giữ giá trị mẫu. Vui lòng thay thế "
                "bằng khóa API hợp lệ trong tệp `.env` và khởi động lại ứng dụng."
            ),
        )

    return EnvironmentStatus(
        is_valid=True,
        api_key=api_key,
        message=f"Đã nhận diện khóa `GEMINI_API_KEY` (Mô hình: `{MODEL_NAME}`)",
    )
