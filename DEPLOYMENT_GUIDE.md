# Báo cáo và Hướng dẫn Triển khai: IdeaCritic AI

> **Ứng dụng Web Hội thoại Đa tác tử (Multi-Agent Chat)** thiết kế theo kiến trúc mô-đun chuẩn sản xuất (production-style), hỗ trợ thẩm định và phản biện ý tưởng dự án / khởi nghiệp với **Streamlit**, **CrewAI (`Process.sequential`)** và **Google Gemini (`gemini/gemini-3.5-flash-lite`)**. Toàn bộ giao diện, trạng thái xử lý và phản hồi AI tuân thủ phong cách văn bản thuần chuẩn mực, chuyên nghiệp (không dùng biểu tượng cảm xúc hay ký hiệu trang trí).

---

## 1. Kiến trúc Mô-đun và Cây Thư mục Dự án

### 1.1. Nguyên tắc Phân tầng Mô-đun

**IdeaCritic AI** tách biệt rõ trách nhiệm giữa 4 lớp chức năng độc lập để dễ bảo trì, mở rộng và kiểm thử:

1. **Lớp Cấu hình (`config/settings.py`)**:
   - Nạp biến môi trường từ tệp `.env` chuẩn UTF-8 thông qua `python-dotenv`.
   - Quản lý tập trung hằng số mô hình (`gemini/gemini-3.5-flash-lite`, hỗ trợ ghi đè qua biến `GEMINI_MODEL` trong `.env`), tham số nhiệt độ (`DEFAULT_TEMPERATURE`), giới hạn ngữ cảnh hội thoại và hàm xác thực `GEMINI_API_KEY` (`validate_environment()`).
2. **Lớp Điều phối Đa tác tử (`agents/crew_manager.py`)**:
   - Định nghĩa độc lập hai AI Agent cùng nhiệm vụ tương ứng:
     - **Tác tử 1 - Kiến trúc sư Sản phẩm**: Mở rộng ý tưởng thô thành bản đề xuất có cấu trúc 4 phần (*Phát biểu vấn đề*, *Người dùng mục tiêu*, *Tính năng cốt lõi cho bản MVP*, *Mô hình doanh thu*).
     - **Tác tử 2 - Nhà đầu tư Phản biện**: Đọc trực tiếp đề xuất của Tác tử 1 qua `context=[architecture_task]`, chỉ ra **3 lỗ hổng/rủi ro thực tế nghiêm trọng nhất** và đề xuất **3 chiến lược giảm thiểu khả thi**.
   - Đóng gói ngữ cảnh hội thoại đa lượt (`build_conversation_context`), vận hành chuỗi thực thi tuần tự (`Process.sequential`) qua `run_validation_crew()`, đồng thời áp dụng bộ lọc `strip_emojis()` bảo đảm văn bản đầu ra luôn thuần túy, chuyên nghiệp.
3. **Lớp Giao diện Hội thoại (`ui/chat_components.py`)**:
   - Đóng gói toàn bộ thành phần Streamlit Chat UI: hồ sơ danh tính vai trò (`ROLE_PROFILES`), CSS phân biệt nhãn màu tối giản tương thích sáng/tối, thanh bên chứa trạng thái API Key, 3 ý tưởng mẫu (hỗ trợ nhấp gửi nhanh và sao chép), nút xóa lịch sử, thẻ chào mừng và bộ hiển thị lịch sử tin nhắn (`st.chat_message`).
4. **Điểm Khởi chạy Chính (`app.py`)**:
   - Giữ mã nguồn gọn gàng, chỉ đảm nhiệm điều phối cấu hình trang, trạng thái phiên (`st.session_state`), ô nhập liệu đáy màn hình (`st.chat_input`), hộp trạng thái xử lý (`st.status`) và kết nối giữa `config`, `ui`, `agents`.

### 1.2. Cây Thư mục Dự án

```text
startup-pitch-critique-agent/
├── app.py                     # Điểm khởi chạy chính điều phối giao diện và luồng xử lý
├── requirements.txt           # Danh sách thư viện phụ thuộc (CrewAI, Streamlit, python-dotenv)
├── .env.example               # Tệp mẫu khai báo biến môi trường GEMINI_API_KEY
├── .env                       # Tệp biến môi trường thực tế (tự tạo từ .env.example, không đẩy lên Git)
├── .gitignore                 # Loại trừ .env, .venv và tệp bộ nhớ đệm khỏi Git
├── DEPLOYMENT_GUIDE.md        # Tài liệu kiến trúc, hướng dẫn cài đặt, vận hành và kiểm thử
├── config/
│   ├── __init__.py            # Xuất các hằng số và hàm kiểm tra môi trường
│   └── settings.py            # Nạp .env, hằng số gemini/gemini-3.5-flash-lite, kiểm tra GEMINI_API_KEY
├── agents/
│   ├── __init__.py            # Xuất hàm điều phối Crew và kết quả thẩm định
│   └── crew_manager.py        # Định nghĩa 2 AI Agent, 2 Task và quy trình Process.sequential
└── ui/
    ├── __init__.py            # Xuất các hàm dựng giao diện Chat UI và quản lý phiên chat
    ├── chat_components.py     # Thanh bên, danh sách lịch sử, ý tưởng mẫu và luồng st.chat_message
    └── history_store.py       # Lưu trữ bền vững lịch sử trò chuyện cục bộ (data/chat_history.json)
```

---

## 2. Sơ đồ Luồng Dữ liệu Đa tác tử (Multi-Agent Data Flow)

### 2.1. Sơ đồ Tương tác giữa Các Mô-đun

```mermaid
flowchart LR
    Env[".env (GEMINI_API_KEY)"] --> Settings["config/settings.py\n(Nạp và kiểm tra cấu hình)"]
    Settings --> App["app.py\n(Điểm khởi chạy và Session State)"]
    App <--> UI["ui/chat_components.py\n(Sidebar, st.chat_message, Nhãn vai trò)"]
    App --> CrewMgr["agents/crew_manager.py\n(CrewAI Process.sequential)"]
    Settings -.->|"MODEL_NAME & API Key"| CrewMgr
    CrewMgr --> Agent1["Agent 1\nKiến trúc sư Sản phẩm"]
    Agent1 -->|"context=[architecture_task]"| Agent2["Agent 2\nNhà đầu tư Phản biện"]
    Agent1 <--> Gemini["Google Gemini\n(gemini/gemini-3.5-flash-lite)"]
    Agent2 <--> Gemini
    Agent2 -->|"ValidationResult"| App
```

### 2.2. Trình tự Luồng Hội thoại Tuần tự

```mermaid
sequenceDiagram
    actor User as Bạn (Nhà sáng lập)
    participant App as app.py (st.chat_input & st.status)
    participant UI as ui/chat_components.py
    participant Config as config/settings.py
    participant Crew as agents/crew_manager.py (CrewAI)
    participant A1 as Kiến trúc sư Sản phẩm
    participant A2 as Nhà đầu tư Phản biện
    participant LLM as Google Gemini (gemini-3.5-flash-lite)

    User->>App: Gửi ý tưởng qua st.chat_input hoặc nhấn Ý tưởng mẫu
    App->>Config: validate_environment() kiểm tra GEMINI_API_KEY
    App->>UI: Lưu và hiển thị tin nhắn người dùng trong st.session_state.messages
    App->>App: Mở hộp trạng thái st.status
    App->>Crew: run_validation_crew(user_idea, prior_history, api_key)

    Crew->>A1: Thực thi Task 1 (Ý tưởng mới + Ngữ cảnh hội thoại gần nhất)
    A1->>LLM: Sinh bản đề xuất 4 phần bằng tiếng Việt văn bản thuần
    LLM-->>A1: Trả về bản đề xuất sản phẩm chuẩn Markdown
    A1-->>Crew: Lưu kết quả architecture_task

    Crew->>A2: Thực thi Task 2 kèm context=[architecture_task]
    A2->>LLM: Phản biện 3 rủi ro cốt tử và 3 chiến lược giảm thiểu
    LLM-->>A2: Trả về bản phản biện đầu tư bằng tiếng Việt văn bản thuần
    A2-->>Crew: Hoàn tất chuỗi Process.sequential

    Crew-->>App: Trả về ValidationResult(architect_proposal, investor_critique)
    App->>UI: Lưu và hiển thị lần lượt phản hồi của Agent 1 rồi đến Agent 2
    UI-->>User: Cập nhật luồng hội thoại với danh tính riêng biệt
```

---

## 3. Yêu cầu Tiên quyết

Đảm bảo môi trường triển khai đáp ứng đầy đủ các điều kiện sau:

- **Python**: Phiên bản **3.10 trở lên** (khuyến nghị Python 3.11 hoặc 3.12). Kiểm tra bằng lệnh `python --version`.
- **Trình quản lý gói**: `pip` (khuyến nghị tạo môi trường ảo bằng `venv`).
- **Khóa Google Gemini API (`GEMINI_API_KEY`)**: Tạo miễn phí tại [Google AI Studio](https://aistudio.google.com/apikey).
- **Kết nối Internet**: Phục vụ cài đặt gói thư viện và gửi yêu cầu suy luận tới mô hình `gemini/gemini-3.5-flash-lite`.

---

## 4. Hướng dẫn Cài đặt và Cấu hình API Key từng bước

### Bước 1: Mở thư mục dự án

```powershell
cd d:\nhiemvu\startup-pitch-critique-agent
```

### Bước 2: Tạo và kích hoạt môi trường ảo (`venv`)

- **Trên Windows (PowerShell):**
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```
  > *Gợi ý: Nếu PowerShell chặn chạy script, thực thi `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` rồi kích hoạt lại.*

- **Trên macOS / Linux:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### Bước 3: Cài đặt thư viện phụ thuộc

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Bước 4: Cấu hình khóa `GEMINI_API_KEY`

1. Truy cập [Google AI Studio](https://aistudio.google.com/apikey), đăng nhập và nhấn **Create API key**.
2. Sao chép tệp mẫu `.env.example` thành tệp `.env`:
   - **Windows (PowerShell):**
     ```powershell
     Copy-Item .env.example .env
     ```
   - **macOS / Linux:**
     ```bash
     cp .env.example .env
     ```
3. Mở tệp `.env` và điền khóa API thực tế:
   ```env
   GEMINI_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
   > **Lưu ý bảo mật:** Không chia sẻ tệp `.env` ra bên ngoài và không đưa tệp này vào kho lưu trữ Git.

### Bước 5: Khởi chạy ứng dụng web

```powershell
streamlit run app.py
```

Trình duyệt sẽ tự động mở tại địa chỉ `http://localhost:8501`.

---

## 5. Hướng dẫn Vận hành Giao diện Hội thoại (Chat UI)

### 5.1. Thành phần Giao diện

- **Thanh bên trái (Sidebar)**:
  - **Giới thiệu nhanh**: Mô tả vai trò phối hợp giữa 2 AI Agent.
  - **Trạng thái cấu hình**: Hiển thị `Trạng thái: Đã nhận diện khóa GEMINI_API_KEY (Mô hình: gemini/gemini-3.5-flash-lite)` khi sẵn sàng, hoặc `Lỗi cấu hình` kèm hướng dẫn cụ thể nếu thiếu/sai khóa.
  - **Lịch sử trò chuyện**: Hiển thị danh sách các cuộc trò chuyện đã lưu (kèm tiêu đề tóm tắt, thời gian cập nhật và số lượt hỏi), cho phép nhấn chọn để mở lại phiên cũ, nhấn **Cuộc trò chuyện mới** để mở phiên mới, hoặc nhấn **Xóa lịch sử trò chuyện** để xóa toàn bộ dữ liệu lịch sử cục bộ (`data/chat_history.json`).
  - **Ý tưởng mẫu dùng thử**: Gồm 3 ý tưởng khởi nghiệp thực tế. Người dùng có thể **nhấp nút để gửi ngay** hoặc mở mục **Xem và sao chép nội dung ý tưởng mẫu** để tùy biến trước khi gửi.

- **Khung Hội thoại Chính**:
  - **Phân biệt danh tính trực quan (không dùng emoji)**:
    - `Bạn (Nhà sáng lập)` - nhãn màu xanh dương.
    - `Kiến trúc sư Sản phẩm` - nhãn màu xanh ngọc (Tác tử 1).
    - `Nhà đầu tư Phản biện` - nhãn màu hổ phách (Tác tử 2).
  - **Hộp trạng thái trực quan (`st.status`)**: Hiển thị tiến trình 2 bước trong lúc hệ thống đang suy luận và tự động thu gọn khi hoàn thành.
  - **Ô nhập liệu đáy màn hình (`st.chat_input`)**: Hỗ trợ gửi ý tưởng mới hoặc trao đổi sâu qua nhiều lượt hội thoại.

### 5.2. Khai thác Hội thoại Đa lượt

Sau lượt thẩm định đầu tiên, bạn có thể tiếp tục đặt câu hỏi nối tiếp để 2 Agent tự động kế thừa ngữ cảnh trước đó (`MAX_HISTORY_MESSAGES = 6` trong `config/settings.py`), ví dụ:
- *"Hãy thu hẹp tệp khách hàng mục tiêu chỉ tập trung vào sinh viên năm cuối ngành CNTT tại Hà Nội và đánh giá lại 3 rủi ro."*
- *"Nếu đổi sang mô hình thu phí đăng ký hằng tháng 99.000đ thì mô hình doanh thu và điểm yếu lớn nhất là gì?"*

### 5.3. Xử lý Nhanh Sự cố Thường gặp

| Hiện tượng | Nguyên nhân | Cách xử lý |
| :--- | :--- | :--- |
| Thanh bên báo lỗi `Chưa tìm thấy biến môi trường GEMINI_API_KEY` | Chưa tạo tệp `.env` hoặc chưa lưu khóa thực. | Sao chép `.env.example` thành `.env`, điền khóa API hợp lệ và chạy lại `streamlit run app.py`. |
| Lỗi `429 / Quota exceeded` | Vượt hạn mức số lượt gọi/phút của gói Gemini miễn phí. | Chờ 30-60 giây rồi thử lại hoặc kiểm tra hạn mức tại Google AI Studio. |
| Lỗi trùng cổng `8501` | Đã có phiên Streamlit khác chạy trên cổng mặc định. | Khởi chạy ở cổng khác: `streamlit run app.py --server.port 8502`. |

---

## 6. Kịch bản Kiểm thử và Xác minh (Verification Scenario)

Thực hiện tuần tự 5 kịch bản dưới đây sau khi khởi chạy ứng dụng để xác nhận toàn bộ các mô-đun vận hành chính xác:

| Bước | Hành động kiểm thử | Kết quả kỳ vọng |
| :--- | :--- | :--- |
| **1. Xác minh cấu hình và khởi động** | Chạy `streamlit run app.py` và mở `http://localhost:8501`. | Ứng dụng nạp thành công các mô-đun `config`, `agents`, `ui`; thanh bên báo `Trạng thái: Đã nhận diện khóa GEMINI_API_KEY (Mô hình: gemini/gemini-3.5-flash-lite)`; khung chat hiển thị thẻ chào mừng 100% tiếng Việt, không có bất kỳ emoji hay ký hiệu trang trí nào. |
| **2. Kiểm thử cộng tác 2 Agent (Lượt 1)** | Nhấn nút ý tưởng mẫu **"Nền tảng giải cứu thực phẩm cuối ngày"** (hoặc nhập ý tưởng tự soạn vào ô chat). | 1) Tin nhắn `Bạn (Nhà sáng lập)` xuất hiện ngay lập tức.<br>2) Hộp trạng thái `Hai AI Agent đang cộng tác thẩm định ý tưởng của bạn...` hiển thị rõ tiến trình 2 bước.<br>3) Lần lượt hiển thị **Kiến trúc sư Sản phẩm** (đủ 4 mục: *Phát biểu vấn đề*, *Người dùng mục tiêu*, *Tính năng cốt lõi cho bản MVP*, *Mô hình doanh thu*) nối tiếp ngay sau là **Nhà đầu tư Phản biện** (*Đánh giá nhanh*, *3 lỗ hổng và rủi ro thực tế nghiêm trọng nhất*, *3 chiến lược giảm thiểu kèm bước kiểm chứng*). Toàn bộ nội dung bằng tiếng Việt thuần túy, không có emoji. |
| **3. Kiểm thử hội thoại đa lượt (Lượt 2)** | Gửi câu hỏi tiếp nối: *"Nếu giai đoạn đầu tôi chỉ hợp tác với 20 tiệm bánh tại Quận 1 TP.HCM để giảm chi phí vận hành thì sao?"* | Lịch sử 3 tin nhắn ở Lượt 1 được giữ nguyên trong `st.session_state.messages`. Cả 2 Agent ở Lượt 2 nắm đúng ngữ cảnh mô hình giải cứu thực phẩm và cập nhật đề xuất/phản biện sát với phạm vi 20 tiệm bánh tại Quận 1. |
| **4. Kiểm thử xóa lịch sử chat** | Nhấn nút **`Xóa lịch sử trò chuyện`** trên thanh bên. | Toàn bộ tin nhắn trong phiên bị xóa sạch, thẻ chào mừng hiển thị trở lại và sẵn sàng bắt đầu phiên mới. |
| **5. Kiểm thử bảo vệ thiếu API Key** | Đặt giá trị mẫu hoặc để trống `GEMINI_API_KEY` trong `.env`, chạy lại ứng dụng và thử gửi ý tưởng. | `config/settings.py` phát hiện khóa không hợp lệ; ứng dụng không bị sập, hiển thị thông báo lỗi cấu hình rõ ràng ở thanh bên và chặn gọi CrewAI kèm hướng dẫn bằng tiếng Việt. |
