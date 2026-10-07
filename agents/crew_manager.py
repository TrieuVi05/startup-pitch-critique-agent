"""
Mô-đun điều phối hệ thống đa tác tử (Multi-Agent) cho IdeaCritic AI.

Định nghĩa:
- Tác tử 1: Kiến trúc sư Sản phẩm (Product Architect Agent)
- Tác tử 2: Nhà đầu tư Phản biện & Chuyên gia Phân tích Rủi ro (Critical Investor Agent)
- Quy trình cộng tác tuần tự (`Process.sequential`) bằng CrewAI sử dụng mô hình Gemini cấu hình trong `config/settings.py`.
"""

import re
from dataclasses import dataclass
from typing import Any

from crewai import Agent, Crew, LLM, Process, Task

from config.settings import (
    DEFAULT_TEMPERATURE,
    MAX_HISTORY_MESSAGES,
    MODEL_NAME,
    get_gemini_api_key,
    is_api_key_configured,
)


@dataclass(frozen=True)
class ValidationResult:
    """Đóng gói cặp phản hồi tuần tự trả về từ 2 AI Agent sau mỗi lượt thẩm định."""

    architect_proposal: str
    investor_critique: str


def build_conversation_context(
    messages: list[dict[str, str]],
    max_messages: int = MAX_HISTORY_MESSAGES,
) -> str:
    """
    Tổng hợp ngắn gọn lịch sử hội thoại gần nhất để các AI Agent duy trì
    ngữ cảnh mạch lạc khi người dùng trao đổi tiếp nối qua nhiều lượt.
    """
    if not messages:
        return "Chưa có lịch sử hội thoại trước đó. Đây là ý tưởng đầu tiên của người dùng."

    recent_messages = messages[-max_messages:]
    formatted_turns: list[str] = []

    for item in recent_messages:
        speaker = item.get("agent_name", "Người tham gia")
        content_preview = item.get("content", "").strip()

        # Giới hạn độ dài mỗi tin nhắn cũ nhằm giữ ngữ cảnh cô đọng và tối ưu chi phí token
        if len(content_preview) > 900:
            content_preview = f"{content_preview[:900]}..."

        formatted_turns.append(f"[{speaker}]:\n{content_preview}")

    return "\n\n---\n\n".join(formatted_turns)


def create_gemini_llm(api_key: str) -> LLM:
    """Khởi tạo bộ kết nối mô hình Google Gemini dùng chung cho các tác tử CrewAI."""
    return LLM(
        model=MODEL_NAME,
        api_key=api_key,
        temperature=DEFAULT_TEMPERATURE,
    )


def create_product_architect_agent(llm_client: LLM) -> Agent:
    """Khởi tạo Tác tử 1: Kiến trúc sư Sản phẩm chuyên xây dựng đề xuất sản phẩm chuẩn mực."""
    return Agent(
        role="Kiến trúc sư Sản phẩm",
        goal=(
            "Chuyển hóa ý tưởng dự án hoặc khởi nghiệp thô sơ của người dùng thành "
            "một bản đề xuất sản phẩm rõ ràng, sắc bén, có tính khả thi cao và "
            "cấu trúc chặt chẽ bằng tiếng Việt."
        ),
        backstory=(
            "Bạn là một Kiến trúc sư Sản phẩm cao cấp với hơn 12 năm kinh nghiệm "
            "xây dựng sản phẩm công nghệ từ con số 0 đến giai đoạn tăng trưởng tại "
            "Đông Nam Á. Bạn nổi tiếng với khả năng định hình đúng nỗi đau thị trường, "
            "cô đọng phạm vi MVP tinh gọn và thiết kế mô hình doanh thu thực tế."
        ),
        llm=llm_client,
        verbose=False,
        allow_delegation=False,
    )


def create_critical_investor_agent(llm_client: LLM) -> Agent:
    """Khởi tạo Tác tử 2: Nhà đầu tư Phản biện chuyên phát hiện rủi ro và đề xuất giải pháp."""
    return Agent(
        role="Nhà đầu tư Phản biện & Chuyên gia Phân tích Rủi ro",
        goal=(
            "Phản biện trực diện, khách quan và sâu sắc bản đề xuất sản phẩm của "
            "Kiến trúc sư Sản phẩm; chỉ ra đúng 3 lỗ hổng/rủi ro thực tế nghiêm trọng "
            "nhất và đưa ra chiến lược giảm thiểu có thể thực thi ngay bằng tiếng Việt."
        ),
        backstory=(
            "Bạn là Giám đốc Đầu tư tại một quỹ đầu tư mạo hiểm giai đoạn sớm "
            "(Seed/Pre-Series A) đã thẩm định hơn 1.000 thương vụ khởi nghiệp. Bạn sắc sảo, "
            "thực tế, không tâng bốc xã giao, luôn nhìn thẳng vào rào cản tăng trưởng, "
            "bài toán hiệu quả kinh tế trên từng đơn vị, rủi ro vận hành và hành vi người dùng, "
            "đồng thời luôn kèm giải pháp thực chiến giúp nhà sáng lập vượt qua rủi ro."
        ),
        llm=llm_client,
        verbose=False,
        allow_delegation=False,
    )


def create_architecture_task(
    architect_agent: Agent,
    user_idea: str,
    conversation_context: str,
) -> Task:
    """Tạo nhiệm vụ cho Tác tử 1: Mở rộng ý tưởng thành bản đề xuất gồm 4 phần cốt lõi."""
    return Task(
        description=(
            "Phân tích đầu vào mới nhất từ người dùng dựa trên ngữ cảnh hội thoại dưới đây "
            "và mở rộng thành một bản đề xuất sản phẩm hoàn chỉnh.\n\n"
            f"=== NGỮ CẢNH HỘI THOẠI TRƯỚC ĐÓ ===\n{conversation_context}\n\n"
            f"=== Ý TƯỞNG / YÊU CẦU MỚI NHẤT CỦA NGƯỜI DÙNG ===\n{user_idea}\n\n"
            "Yêu cầu trình bày hoàn toàn bằng tiếng Việt tự nhiên, chuyên nghiệp, định dạng Markdown "
            "rõ ràng và bắt buộc bao gồm đầy đủ 4 mục sau:\n"
            "### 1. Phát biểu vấn đề\n"
            "- Nêu rõ nỗi đau cốt lõi, nguyên nhân và lý do cần giải quyết ở thời điểm hiện tại.\n"
            "### 2. Người dùng mục tiêu\n"
            "- Xác định rõ phân khúc khách hàng tiên phong, đặc điểm hành vi và động lực chi trả.\n"
            "### 3. Tính năng cốt lõi cho bản MVP\n"
            "- Liệt kê 3-5 tính năng tối thiểu nhưng đủ tạo giá trị cốt lõi, tránh dàn trải.\n"
            "### 4. Mô hình doanh thu\n"
            "- Đề xuất cách kiếm tiền khả thi, cấu trúc giá dự kiến và nguồn thu chính.\n\n"
            "Lưu ý bắt buộc:\n"
            "- Nếu người dùng đang tinh chỉnh hoặc hỏi tiếp về ý tưởng cũ, hãy cập nhật "
            "đề xuất bám sát phản hồi mới nhất của họ.\n"
            "- Tuyệt đối KHÔNG sử dụng bất kỳ biểu tượng cảm xúc (emoji) hoặc ký hiệu trang trí nào "
            "trong toàn bộ câu trả lời; chỉ dùng văn bản thuần chuyên nghiệp và tiêu đề Markdown chuẩn."
        ),
        expected_output=(
            "Bản đề xuất sản phẩm có cấu trúc bằng tiếng Việt chuẩn Markdown gồm đủ 4 mục: "
            "Phát biểu vấn đề, Người dùng mục tiêu, Tính năng cốt lõi cho bản MVP và Mô hình doanh thu."
        ),
        agent=architect_agent,
    )


def create_critique_task(
    investor_agent: Agent,
    architecture_task: Task,
    user_idea: str,
) -> Task:
    """Tạo nhiệm vụ cho Tác tử 2: Phản biện trực tiếp kết quả từ nhiệm vụ của Tác tử 1."""
    return Task(
        description=(
            "Đọc kỹ bản đề xuất sản phẩm vừa được Kiến trúc sư Sản phẩm xây dựng (trong ngữ cảnh đầu vào) "
            "cùng ý tưởng gốc của người dùng:\n"
            f"\"{user_idea}\"\n\n"
            "Hãy đứng ở góc nhìn nhà đầu tư mạo hiểm để phản biện thẳng thắn, có căn cứ thực tế "
            "và trình bày hoàn toàn bằng tiếng Việt chuẩn Markdown theo cấu trúc sau:\n"
            "### 1. Đánh giá nhanh của nhà đầu tư\n"
            "- Nhận định ngắn gọn 2-3 câu về điểm sáng và mức độ sẵn sàng của ý tưởng.\n"
            "### 2. Ba lỗ hổng và rủi ro thực tế nghiêm trọng nhất\n"
            "- Liệt kê chính xác 3 rủi ro cốt tử (ví dụ: chi phí thu hút khách hàng, "
            "bài toán cung-cầu ban đầu, rào cản cạnh tranh, pháp lý, thói quen người dùng, biên lợi nhuận...).\n"
            "- Với mỗi rủi ro, giải thích cụ thể vì sao nó dễ khiến dự án thất bại trong thực tế.\n"
            "### 3. Chiến lược giảm thiểu rủi ro và bước kiểm chứng hành động ngay\n"
            "- Tương ứng với từng rủi ro (1, 2, 3), đề xuất hành động giảm thiểu cụ thể, "
            "kèm thí nghiệm kiểm chứng nhanh có thể triển khai ngay trong 2-4 tuần đầu.\n\n"
            "Yêu cầu bắt buộc: Giọng văn chuyên nghiệp, sắc bén, mang tính xây dựng, đi thẳng vào trọng tâm; "
            "tuyệt đối KHÔNG sử dụng bất kỳ biểu tượng cảm xúc (emoji) hoặc ký hiệu trang trí nào "
            "trong toàn bộ câu trả lời."
        ),
        expected_output=(
            "Bản phản biện đầu tư bằng tiếng Việt chuẩn Markdown gồm: đánh giá nhanh, "
            "đúng 3 lỗ hổng/rủi ro thực tế nghiêm trọng nhất và 3 chiến lược giảm thiểu khả thi."
        ),
        agent=investor_agent,
        context=[architecture_task],
    )


# Biểu thức chính quy loại bỏ biểu tượng cảm xúc và ký hiệu trang trí nhưng giữ nguyên tiếng Việt
EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0000FE0F"
    "\U0000200D"
    "\U000020E3"
    "]+",
    flags=re.UNICODE,
)


def strip_emojis(text: str) -> str:
    """Loại bỏ mọi biểu tượng cảm xúc hoặc ký hiệu trang trí khỏi văn bản đầu ra."""
    cleaned = EMOJI_PATTERN.sub("", text)
    # Dọn khoảng trắng dư sau dấu tiêu đề Markdown nếu có ký hiệu bị xóa
    cleaned = re.sub(r"(?m)^(#+\s+)\s+", r"\1", cleaned)
    cleaned = re.sub(r"(?m)^(-\s+)\s+", r"\1", cleaned)
    return cleaned.strip()


def extract_task_output(task: Task, crew_result: Any, task_index: int) -> str:
    """
    Trích xuất nội dung văn bản thô (`.raw`) từ kết quả của từng Task trong CrewAI
    kèm cơ chế dự phòng an toàn và lọc sạch biểu tượng cảm xúc.
    """
    if getattr(task, "output", None) is not None and getattr(task.output, "raw", None):
        return strip_emojis(str(task.output.raw))

    tasks_output = getattr(crew_result, "tasks_output", None)
    if tasks_output and len(tasks_output) > task_index:
        raw_text = getattr(tasks_output[task_index], "raw", None)
        if raw_text:
            return strip_emojis(str(raw_text))

    if task_index == 1 and getattr(crew_result, "raw", None):
        return strip_emojis(str(crew_result.raw))

    return "Không thể trích xuất nội dung phản hồi từ tác tử. Vui lòng thử lại."


def run_validation_crew(
    user_idea: str,
    chat_history: list[dict[str, str]] | None = None,
    api_key: str | None = None,
) -> ValidationResult:
    """
    Khởi tạo và vận hành chuỗi 2 AI Agent tuần tự (`Process.sequential`):
    1. Kiến trúc sư Sản phẩm tạo bản đề xuất 4 phần.
    2. Nhà đầu tư Phản biện đánh giá đề xuất đó, chỉ ra 3 rủi ro lớn nhất và giải pháp.
    """
    resolved_api_key = get_gemini_api_key() if api_key is None else api_key.strip()
    if not is_api_key_configured(resolved_api_key):
        raise ValueError(
            "Thiếu khóa GEMINI_API_KEY hợp lệ. Vui lòng cấu hình trong tệp .env."
        )

    conversation_context = build_conversation_context(chat_history or [])
    llm_client = create_gemini_llm(resolved_api_key)

    product_architect = create_product_architect_agent(llm_client)
    critical_investor = create_critical_investor_agent(llm_client)

    architecture_task = create_architecture_task(
        architect_agent=product_architect,
        user_idea=user_idea,
        conversation_context=conversation_context,
    )
    critique_task = create_critique_task(
        investor_agent=critical_investor,
        architecture_task=architecture_task,
        user_idea=user_idea,
    )

    # Điều phối hai tác tử thực thi tuần tự để Tác tử 2 phản biện trực tiếp kết quả của Tác tử 1
    validation_crew = Crew(
        agents=[product_architect, critical_investor],
        tasks=[architecture_task, critique_task],
        process=Process.sequential,
        verbose=False,
    )

    crew_result = validation_crew.kickoff()

    architect_proposal = extract_task_output(architecture_task, crew_result, task_index=0)
    investor_critique = extract_task_output(critique_task, crew_result, task_index=1)

    return ValidationResult(
        architect_proposal=architect_proposal,
        investor_critique=investor_critique,
    )
