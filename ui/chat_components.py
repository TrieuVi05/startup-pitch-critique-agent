"""
Mô-đun thành phần giao diện hội thoại (Chat UI) bằng Streamlit cho IdeaCritic AI.

Chịu trách nhiệm:
- Định nghĩa danh tính hiển thị chuẩn mực cho Người dùng và 2 AI Agent (không dùng emoji hay ký hiệu trang trí).
- Hiển thị thanh bên (mô tả ứng dụng, trạng thái API Key, ý tưởng mẫu gửi nhanh/sao chép, nút xóa lịch sử).
- Khởi tạo trạng thái trò chuyện và hiển thị luồng tin nhắn (`st.chat_message`).
"""

import streamlit as st

from config.settings import EnvironmentStatus

# ==============================================================================
# HỒ SƠ DANH TÍNH HIỂN THỊ CHO TỪNG VAI TRÒ TRONG KHUNG CHAT
# ==============================================================================

ROLE_PROFILES: dict[str, dict[str, str]] = {
    "user": {
        "chat_role": "user",
        "agent_name": "Bạn (Nhà sáng lập)",
        "avatar": "user",
        "badge_class": "role-badge-user",
        "subtitle": "Ý tưởng gửi thẩm định",
    },
    "product_architect": {
        "chat_role": "assistant",
        "agent_name": "Kiến trúc sư Sản phẩm",
        "avatar": "assistant",
        "badge_class": "role-badge-architect",
        "subtitle": "Tác tử 1 - Xây dựng bản đề xuất sản phẩm",
    },
    "critical_investor": {
        "chat_role": "assistant",
        "agent_name": "Nhà đầu tư Phản biện",
        "avatar": "assistant",
        "badge_class": "role-badge-investor",
        "subtitle": "Tác tử 2 - Phân tích rủi ro và chiến lược giảm thiểu",
    },
}

# Danh sách các ý tưởng khởi nghiệp mẫu giúp người dùng kiểm thử nhanh
SAMPLE_IDEAS: list[dict[str, str]] = [
    {
        "title": "Nền tảng giải cứu thực phẩm cuối ngày",
        "prompt": (
            "Ứng dụng kết nối các tiệm bánh, quán ăn và siêu thị địa phương với "
            "người tiêu dùng để bán lại thực phẩm còn tươi ngon vào cuối ngày với "
            "mức giảm giá 50% theo hình thức túi bất ngờ, giúp giảm lãng phí thực phẩm."
        ),
    },
    {
        "title": "Trợ lý AI luyện phỏng vấn cho sinh viên",
        "prompt": (
            "Nền tảng web ứng dụng AI mô phỏng phỏng vấn xin việc theo đúng mô tả công việc "
            "và ngành nghề tại Việt Nam, chấm điểm câu trả lời, nhận xét cách trình bày và "
            "gợi ý chỉnh sửa hồ sơ ứng tuyển tự động cho sinh viên năm cuối."
        ),
    },
    {
        "title": "Công cụ quản lý dòng tiền cho Freelancer",
        "prompt": (
            "Ứng dụng SaaS gọn nhẹ dành cho người làm việc tự do và nhóm sáng tạo nhỏ tại Việt Nam "
            "để tự động tạo báo giá, nhắc thanh toán công nợ qua Zalo/Email, theo dõi "
            "dòng tiền theo từng dự án và ước tính thuế thu nhập cá nhân."
        ),
    },
]


def inject_custom_styles() -> None:
    """Chèn CSS nhẹ giúp tách biệt trực quan từng vai trò theo phong cách tối giản, chuyên nghiệp."""
    st.markdown(
        """
        <style>
            .app-header-subtitle {
                font-size: 0.96rem;
                opacity: 0.85;
                margin-top: -0.4rem;
                margin-bottom: 1.25rem;
            }
            .role-header {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                flex-wrap: wrap;
                margin-bottom: 0.45rem;
            }
            .role-badge {
                display: inline-block;
                padding: 0.16rem 0.62rem;
                border-radius: 999px;
                font-size: 0.8rem;
                font-weight: 600;
                letter-spacing: 0.01em;
            }
            .role-badge-user {
                background-color: rgba(59, 130, 246, 0.16);
                color: #2563eb;
                border: 1px solid rgba(59, 130, 246, 0.35);
            }
            .role-badge-architect {
                background-color: rgba(16, 185, 129, 0.16);
                color: #059669;
                border: 1px solid rgba(16, 185, 129, 0.35);
            }
            .role-badge-investor {
                background-color: rgba(245, 158, 11, 0.16);
                color: #d97706;
                border: 1px solid rgba(245, 158, 11, 0.38);
            }
            .role-subtitle {
                font-size: 0.78rem;
                opacity: 0.7;
            }
            .welcome-card {
                padding: 1.15rem 1.25rem;
                border-radius: 0.85rem;
                border: 1px solid rgba(128, 128, 128, 0.25);
                background-color: rgba(128, 128, 128, 0.06);
                margin-bottom: 1.25rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_chat_state() -> None:
    """Khởi tạo các khóa trạng thái cần thiết trong `st.session_state` cho phiên hội thoại."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None


def append_chat_message(role_key: str, content: str) -> dict[str, str]:
    """Tạo bản ghi tin nhắn chuẩn hóa và lưu vào `st.session_state.messages`."""
    profile = ROLE_PROFILES.get(role_key, ROLE_PROFILES["user"])
    message_record = {
        "role_key": role_key,
        "agent_name": profile["agent_name"],
        "avatar": profile["avatar"],
        "content": content,
    }
    st.session_state.messages.append(message_record)
    return message_record


def render_app_header() -> None:
    """Hiển thị tiêu đề chính và dòng mô tả ngắn gọn ở đầu khu vực trò chuyện."""
    st.title("IdeaCritic AI")
    st.markdown(
        '<p class="app-header-subtitle">'
        "Hội thoại thẩm định dự án cùng <strong>Kiến trúc sư Sản phẩm</strong> và "
        "<strong>Nhà đầu tư Phản biện</strong>"
        "</p>",
        unsafe_allow_html=True,
    )


def render_welcome_banner() -> None:
    """Hiển thị thẻ hướng dẫn mở đầu khi cuộc trò chuyện chưa có tin nhắn nào."""
    st.markdown(
        """
        <div class="welcome-card">
            <strong>Chào mừng bạn đến với IdeaCritic AI</strong><br><br>
            Hãy mô tả ngắn gọn ý tưởng dự án hoặc startup của bạn ở ô nhập liệu bên dưới
            (hoặc chọn nhanh một <em>Ý tưởng mẫu</em> ở thanh bên trái).<br><br>
            1. <strong>Kiến trúc sư Sản phẩm</strong> sẽ mở rộng ý tưởng thành bản đề xuất gồm 4 phần: phát biểu vấn đề, người dùng mục tiêu, tính năng cốt lõi cho bản MVP và mô hình doanh thu.<br>
            2. <strong>Nhà đầu tư Phản biện</strong> sẽ phản biện ngay sau đó để chỉ ra 3 rủi ro thực tế nghiêm trọng nhất cùng chiến lược giảm thiểu khả thi.<br>
            3. Bạn có thể tiếp tục đặt câu hỏi hoặc tinh chỉnh ý tưởng qua nhiều lượt hội thoại liên tiếp.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chat_message(message: dict[str, str]) -> None:
    """Hiển thị một bong bóng tin nhắn kèm nhãn vai trò phân biệt rõ ràng."""
    role_key = message.get("role_key", "user")
    profile = ROLE_PROFILES.get(role_key, ROLE_PROFILES["user"])
    avatar = message.get("avatar", profile["avatar"])
    agent_name = message.get("agent_name", profile["agent_name"])

    with st.chat_message(name=profile["chat_role"], avatar=avatar):
        st.markdown(
            (
                '<div class="role-header">'
                f'<span class="role-badge {profile["badge_class"]}">{agent_name}</span>'
                f'<span class="role-subtitle">{profile["subtitle"]}</span>'
                "</div>"
            ),
            unsafe_allow_html=True,
        )
        st.markdown(message["content"])


def render_chat_history(messages: list[dict[str, str]]) -> None:
    """Hiển thị toàn bộ lịch sử tin nhắn đã lưu theo đúng thứ tự thời gian."""
    for saved_message in messages:
        render_chat_message(saved_message)


def render_sidebar(env_status: EnvironmentStatus) -> None:
    """
    Hiển thị thanh bên gồm:
    - Giới thiệu ứng dụng và vai trò 2 AI Agent.
    - Trạng thái kiểm tra khóa `GEMINI_API_KEY`.
    - Danh sách ý tưởng mẫu (hỗ trợ nhấp gửi nhanh và mở rộng để sao chép).
    - Nút xóa toàn bộ lịch sử trò chuyện.
    """
    with st.sidebar:
        st.title("IdeaCritic AI")
        st.caption("Trợ lý Multi-Agent thẩm định ý tưởng khởi nghiệp")

        st.markdown(
            "Nhập một ý tưởng dự án hoặc startup thô sơ. Hai AI Agent chuyên biệt sẽ "
            "lần lượt cộng tác ngay trong khung hội thoại:\n"
            "1. **Kiến trúc sư Sản phẩm**: Mở rộng thành bản đề xuất 4 phần chuẩn mực.\n"
            "2. **Nhà đầu tư Phản biện**: Mổ xẻ 3 rủi ro thực tế lớn nhất và giải pháp."
        )

        # Hiển thị kết quả kiểm tra biến môi trường GEMINI_API_KEY
        if env_status.is_valid:
            st.success(f"Trạng thái: {env_status.message}")
        else:
            st.error(f"Lỗi cấu hình: {env_status.message}")

        st.divider()

        # Khu vực ý tưởng mẫu hỗ trợ nhấp chọn nhanh hoặc sao chép thủ công
        st.subheader("Ý tưởng mẫu dùng thử")
        st.caption("Nhấp vào nút để gửi ngay vào khung chat hoặc mở mục bên dưới để sao chép.")

        for idx, sample in enumerate(SAMPLE_IDEAS):
            if st.button(
                sample["title"],
                key=f"sample_idea_btn_{idx}",
                use_container_width=True,
                help="Nhấp để gửi trực tiếp ý tưởng mẫu này cho 2 AI Agent thẩm định",
            ):
                st.session_state.pending_prompt = sample["prompt"]
                st.rerun()

        with st.expander("Xem và sao chép nội dung ý tưởng mẫu"):
            for sample in SAMPLE_IDEAS:
                st.markdown(f"**{sample['title']}**")
                st.code(sample["prompt"], language=None)

        st.divider()

        # Nút làm mới hoàn toàn phiên hội thoại hiện tại
        if st.button(
            "Xóa lịch sử trò chuyện",
            key="clear_chat_btn",
            type="secondary",
            use_container_width=True,
        ):
            st.session_state.messages = []
            st.session_state.pending_prompt = None
            st.rerun()

        st.caption("Vận hành bởi CrewAI | Google Gemini 2.5 Flash | Streamlit")
