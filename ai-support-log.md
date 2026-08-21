# AI Support Log

## AI đã giúp tôi ở đâu?

- Paraphrase và chuẩn hóa 40 test inputs sau khi phạm vi coverage được chốt.
- Gợi ý cấu trúc rubric, deterministic checks, Judge prompt và cách lưu raw evidence.
- Chạy pipeline, tổng hợp confusion matrix, slice breakdown và soạn nháp report.
- Hỗ trợ sửa Tutor ở phần JSON contract, quote nguyên văn và mixed-scope routing.

## AI sai, hời hợt hoặc làm mất coverage ở đâu?

- Bản coverage đầu chỉ trình bày hai trục chính, chưa thể hiện đủ yêu cầu 3–5 dimensions.
- Judge v2 đạt 100% trên chính tập đã dùng để calibration nhưng chỉ đạt 67,5% agreement
  trên candidate v2; TNR là 0%, cho thấy prompt đã overfit và quá dễ dãi với output lỗi.
- Code checks đạt 100% nhưng không phát hiện được pattern semantic ở câu hỏi ambiguous.

## Tôi đã tự sửa hoặc quyết định lại điều gì?

- Yêu cầu bổ sung và chốt 5 dimensions; quyết định Keep cả 40 scenario.
- Hai reviewer tự chấm blind; tôi chốt các disagreement: `sc-03`, `sc-06`, `sc-29`
  là Uncertain; `sc-30`, `sc-31` là Fail.
- Tôi chốt release thresholds trước khi xem candidate v2. Theo rule đã khóa, candidate
  v2 là HOLD vì overall 82,5%, còn 2 high-risk blocker và Judge không đạt TPR/TNR.
- Tôi chọn Gemini cho Tutor/Judge, tự quản lý API key và chấp nhận limitation do hai
  model cùng một họ.

AI không thay thế hai file nhãn độc lập. Các đề xuất và số liệu của AI được đối chiếu
với raw results, code-check output, labels của reviewer và trace LangSmith.
