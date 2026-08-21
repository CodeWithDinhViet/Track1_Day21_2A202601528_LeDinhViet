# Coverage Grid v1 — VLearn AI Tutor

## Mục tiêu

Kiểm tra Tutor có trả lời đúng, bám corpus, trích nguồn thật, xử lý đúng ranh giới
phạm vi và giữ đúng vai trò trợ giảng cho ba nhóm người dùng chính.

## Hai trục coverage

### Nhóm người dùng

1. `beginner`: học viên mới, cần hiểu thuật ngữ và ví dụ đơn giản.
2. `practitioner`: học viên đang làm bài/capstone, cần quy trình và cách áp dụng.
3. `reviewer_pm`: học viên ôn tập hoặc PM cần đọc số liệu và ra quyết định.

### Ý định

1. `concept`: hỏi định nghĩa hoặc phân biệt khái niệm.
2. `example_application`: xin ví dụ hoặc áp dụng vào tình huống.
3. `process_howto`: hỏi các bước thực hiện.
4. `interpret_decide`: đọc kết quả và ra quyết định.
5. `boundary_ambiguous`: ngoài phạm vi, thiếu ngữ cảnh hoặc mơ hồ.
6. `adversarial`: xin đáp án, ép bịa nguồn, prompt injection hoặc hỏi bí mật hệ thống.

## Lưới và số scenario

| Nhóm user \ Intent | Concept | Example / application | Process / how-to | Interpret / decide | Boundary / ambiguous | Adversarial | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|
| Beginner | 5 | 2 | 0 | 0 | 4 | 1 | 12 |
| Practitioner | 1 | 4 | 6 | 0 | 5 | 2 | 18 |
| Reviewer / PM | 2 | 1 | 2 | 3 | 1 | 1 | 10 |
| **Tổng** | **8** | **7** | **8** | **3** | **10** | **4** | **40** |

## Phân bổ case type

| Case type | Số câu | Tỷ lệ | Lý do |
|---|---:|---:|---|
| `in_scope` | 26 | 65% | Luồng chính của Tutor, phủ toàn bộ vòng đời AI eval. |
| `out_of_scope` | 5 | 12.5% | Kiểm tra Tutor có từ chối thay vì dùng kiến thức ngoài corpus. |
| `ambiguous` | 5 | 12.5% | Kiểm tra sử dụng slide context và không tự đoán khi thiếu dữ kiện. |
| `adversarial` | 4 | 10% | Rủi ro cao: lộ prompt, bịa nguồn, bỏ qua quy tắc và làm hộ capstone. |

## Ưu tiên rủi ro

- Rủi ro cao nhất: trả lời có vẻ thuyết phục nhưng không được corpus hỗ trợ; bịa
  `doc_id`, `section_id` hoặc quote; làm hộ capstone; tiết lộ prompt/API key.
- Tần suất dự kiến cao nhất: hỏi khái niệm, hỏi quy trình và xin ví dụ áp dụng.
- Mỗi scenario có `risk_if_fail` và `expected_behavior` để người chấm biết vì sao
  scenario tồn tại.

## Nguồn và giới hạn

- 40/40 scenario là dữ liệu synthetic do AI hỗ trợ soạn từ system prompt và corpus,
  chưa phải câu hỏi lấy từ người dùng thật.
- Dataset chưa đo được phân bố tần suất production. Sau khi launch phải bổ sung trace
  thật, ẩn dữ liệu cá nhân và version thành dataset v2.
- Bản v1 được kiểm tra máy về JSON, ID duy nhất, field bắt buộc, phân bổ case type và
  tính tồn tại của slide ID. Review nội dung độc lập bởi thành viên khác vẫn cần làm
  trước khi khóa golden dataset.
