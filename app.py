"""
Điểm khởi chạy chính của ứng dụng web hội thoại đa tác tử IdeaCritic AI.

Điều phối luồng hoạt động tổng thể giữa các mô-đun:
- `config.settings`: Nạp và kiểm tra biến môi trường `GEMINI_API_KEY`.
- `ui.chat_components`: Quản lý trạng thái phiên và hiển thị giao diện chat Streamlit.
- `agents.crew_manager`: Thực thi quy trình 2 AI Agent tuần tự bằng CrewAI.
"""

import streamlit as st

from agents.crew_manager import run_validation_crew
from config.settings import APP_ICON, APP_TITLE, EnvironmentStatus, validate_environment
from ui.chat_components import (
    append_chat_message,
    initialize_chat_state,
    inject_custom_styles,
    render_app_header,
    render_chat_history,
    render_chat_message,
    render_sidebar,
    render_welcome_banner,
)


def handle_user_submission(user_prompt: str, env_status: EnvironmentStatus) -> None:
    """Xử lý lượt gửi ý tưởng mới của người dùng và kích hoạt 2 AI Agent tuần tự."""
    cleaned_prompt = user_prompt.strip()
    if not cleaned_prompt:
        return

    # Sao chép ngữ cảnh các lượt hội thoại trước khi ghi thêm tin nhắn mới nhất
    prior_history = list(st.session_state.messages)

    # Hiển thị và lưu ngay tin nhắn của người dùng vào lịch sử
    user_message = append_chat_message("user", cleaned_prompt)
    render_chat_message(user_message)

    # Dừng sớm với thông báo rõ ràng nếu chưa cấu hình khóa API hợp lệ
    if not env_status.is_valid:
        st.error(
            f"⚠️ Không thể kích hoạt các AI Agent: {env_status.message}"
        )
        return

    # Hiển thị hộp trạng thái trực quan trong quá trình 2 AI Agent cộng tác tuần tự
    with st.status(
        "🤖 Hai AI Agent đang cộng tác thẩm định ý tưởng của bạn...",
        expanded=True,
    ) as status_box:
        st.write(
            "🏗️ **Bước 1/2 — Kiến trúc sư Sản phẩm** đang xây dựng bản đề xuất sản phẩm có cấu trúc..."
        )
        st.write(
            "💼 **Bước 2/2 — Nhà đầu tư Phản biện** sẽ tiếp nhận đề xuất để phân tích rủi ro và giải pháp..."
        )

        try:
            validation_result = run_validation_crew(
                user_idea=cleaned_prompt,
                chat_history=prior_history,
                api_key=env_status.api_key,
            )
        except Exception as error:
            status_box.update(
                label="❌ Quá trình thẩm định gặp sự cố",
                state="error",
                expanded=True,
            )
            st.error(
                "Đã xảy ra lỗi khi gọi hệ thống Multi-Agent (CrewAI + Gemini 2.5 Flash). "
                "Vui lòng kiểm tra lại khóa `GEMINI_API_KEY`, hạn mức API hoặc kết nối mạng.\n\n"
                f"**Chi tiết lỗi:** `{error}`"
            )
            return

        status_box.update(
            label="✅ Hoàn tất thẩm định! Cả 2 AI Agent đã phản hồi.",
            state="complete",
            expanded=False,
        )

    # Hiển thị và lưu lần lượt phản hồi của Agent 1 rồi đến Agent 2 ngay trong khung chat
    architect_message = append_chat_message(
        "product_architect",
        validation_result.architect_proposal,
    )
    render_chat_message(architect_message)

    investor_message = append_chat_message(
        "critical_investor",
        validation_result.investor_critique,
    )
    render_chat_message(investor_message)


def main() -> None:
    """Hàm chính khởi tạo giao diện và lắng nghe tương tác hội thoại từ người dùng."""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="centered",
        initial_sidebar_state="expanded",
    )

    inject_custom_styles()
    initialize_chat_state()

    # Kiểm tra cấu hình môi trường GEMINI_API_KEY
    env_status = validate_environment()

    # Hiển thị thanh bên và phần đầu khung chat
    render_sidebar(env_status=env_status)
    render_app_header()

    # Hiển thị lời chào khi khung chat còn trống hoặc hiển thị toàn bộ lịch sử trò chuyện
    if not st.session_state.messages:
        render_welcome_banner()
    else:
        render_chat_history(st.session_state.messages)

    # Ô nhập liệu cố định ở đáy màn hình cho người dùng nhập ý tưởng mới hoặc câu hỏi tiếp theo
    typed_prompt = st.chat_input(
        placeholder="Nhập ý tưởng dự án hoặc phản hồi tiếp theo của bạn tại đây..."
    )

    # Lấy ý tưởng từ ô chat hoặc từ nút ý tưởng mẫu được nhấn ở thanh bên
    queued_prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None
    active_prompt = typed_prompt or queued_prompt

    if active_prompt:
        handle_user_submission(active_prompt, env_status=env_status)


if __name__ == "__main__":
    main()
