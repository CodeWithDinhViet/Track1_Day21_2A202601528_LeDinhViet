# AI Support Log

> Ghi lại bạn đã dùng AI (ChatGPT/Claude/Kimi...) ở những bước nào khi làm deliverables.
> Trung thực là một phần của bài nộp — không ai làm một mình, quan trọng là bạn giữ
> quyền kiểm soát chất lượng.

| # | Bước                     | AI dùng để làm gì                                                         | Bạn kiểm chứng kết quả thế nào                                                                                       |
| - | -------------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------- |
| 1 | Thiết kế coverage        | AI đề xuất 5 dimensions, grid và 40 scenario                               | Kiểm tra đủ 40 ID, phân bổ từng dimension và slide ID tồn tại; người nộp yêu cầu sửa từ 2 lên 5 dimensions |
| 2 | Chạy và phân tích eval | AI cấu hình runner, chạy Tutor, tổng hợp schema/citation/tool-call/tokens | 44 test offline pass; giữ raw`results-v1.jsonl` và trace LangSmith để đối chiếu                                    |
| 3 | Rubric và routing         | AI đề xuất tiêu chí blocker và route Code/Judge/Human                    | Đối chiếu output contract trong system prompt; thêm 2 code check riêng và chạy trên 40 row                          |
| 4 | Golden labels              | AI đề xuất Pass/Fail kèm note cho 40 output                                | Người nộp mở kết quả, review và xác nhận`labels.csv`; giữ bản AI-assisted riêng để minh bạch               |
| 5 | Calibrate Judge            | AI chạy 2 vòng, phân tích confusion matrix và thêm code evidence + near-miss | Giữ model/temperature/dataset cố định; lưu prompt và verdict từng vòng; không coi 100% in-sample là held-out validation |

- **Phần AI gợi ý bị bác bỏ/sửa:** coverage ban đầu chỉ trình bày hai trục chính,
  chưa đáp ứng yêu cầu 3–5 dimensions. Người nộp yêu cầu bổ sung; bản chốt dùng đúng
  5 dimensions và lưu trực tiếp trong metadata từng scenario.
- **Phần người nộp tự quyết:** xác nhận golden labels sau review; lựa chọn provider và
  quản lý API keys/credit; đồng ý dùng Gemini Judge miễn phí và chấp nhận limitation
  cùng họ model; quyết định cuối Ship/Hold sau khi xem scorecard.
