"""Gói thành phần giao diện hội thoại (Chat UI) và lưu trữ lịch sử trò chuyện."""

from ui.chat_components import (
    ROLE_PROFILES,
    SAMPLE_IDEAS,
    append_chat_message,
    initialize_chat_state,
    inject_custom_styles,
    render_app_header,
    render_chat_history,
    render_chat_message,
    render_sidebar,
    render_welcome_banner,
    start_new_conversation,
)

__all__ = [
    "ROLE_PROFILES",
    "SAMPLE_IDEAS",
    "append_chat_message",
    "initialize_chat_state",
    "inject_custom_styles",
    "render_app_header",
    "render_chat_history",
    "render_chat_message",
    "render_sidebar",
    "render_welcome_banner",
    "start_new_conversation",
]
