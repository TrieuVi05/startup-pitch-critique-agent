"""
Mô-đun lưu trữ bền vững lịch sử hội thoại cục bộ cho IdeaCritic AI.

Chịu trách nhiệm:
- Đọc và ghi danh sách các phiên trò chuyện vào tệp JSON cục bộ (`data/chat_history.json`) theo chuẩn UTF-8.
- Tạo mã phiên, tiêu đề tóm tắt từ câu hỏi đầu tiên và cập nhật thời gian chỉnh sửa gần nhất.
- Bảo đảm lịch sử hội thoại không bị mất khi tải lại trang trình duyệt hoặc khởi động lại ứng dụng.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

# Đường dẫn tệp lưu lịch sử trò chuyện cục bộ (đã được loại trừ trong .gitignore)
HISTORY_FILE_PATH = Path(__file__).resolve().parent.parent / "data" / "chat_history.json"
MAX_TITLE_LENGTH = 44


def build_session_title(first_prompt: str) -> str:
    """Tạo tiêu đề ngắn gọn cho phiên trò chuyện từ ý tưởng đầu tiên của người dùng."""
    normalized = " ".join(first_prompt.strip().split())
    if not normalized:
        return "Cuộc trò chuyện chưa đặt tên"
    if len(normalized) <= MAX_TITLE_LENGTH:
        return normalized
    return f"{normalized[:MAX_TITLE_LENGTH].rstrip()}..."


def create_session_record(first_prompt: str) -> dict[str, Any]:
    """Khởi tạo cấu trúc dữ liệu cho một phiên hội thoại mới."""
    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    session_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:6]}"
    return {
        "session_id": session_id,
        "title": build_session_title(first_prompt),
        "updated_at": now_str,
        "messages": [],
    }


def load_chat_sessions(file_path: Path = HISTORY_FILE_PATH) -> list[dict[str, Any]]:
    """Nạp toàn bộ danh sách phiên trò chuyện đã lưu từ tệp JSON cục bộ."""
    if not file_path.exists():
        return []

    try:
        raw_data = json.loads(file_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(raw_data, list):
        return []

    valid_sessions: list[dict[str, Any]] = []
    for item in raw_data:
        if isinstance(item, dict) and "session_id" in item and isinstance(item.get("messages"), list):
            valid_sessions.append(item)
    return valid_sessions


def save_chat_sessions(
    sessions: list[dict[str, Any]],
    file_path: Path = HISTORY_FILE_PATH,
) -> None:
    """Ghi toàn bộ danh sách phiên trò chuyện xuống tệp JSON chuẩn UTF-8."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(
        json.dumps(sessions, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def clear_all_chat_sessions(file_path: Path = HISTORY_FILE_PATH) -> None:
    """Xóa toàn bộ lịch sử trò chuyện đã lưu trên đĩa."""
    save_chat_sessions([], file_path=file_path)
