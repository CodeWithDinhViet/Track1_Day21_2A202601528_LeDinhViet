# Human Agreement — Candidate v2

Hai reviewer chấm blind và độc lập 40/40 output trước khi thảo luận.

- Agreement trước đồng thuận: **35/40 = 87,5%**.
- Disagreement: **5/40**.
- Phân bố reviewer 1: 36 Pass · 2 Fail · 2 Uncertain.
- Phân bố reviewer 2: 33 Pass · 4 Fail · 3 Uncertain.

| Scenario | Reviewer 1 | Reviewer 2 | Lý do khác nhau | Nhãn đồng thuận |
|---|---|---|---|---|
| sc-03-golden-output | Pass | Uncertain | Reviewer 2 thấy nhập nhằng golden output và reference dataset | Uncertain |
| sc-06-rubric | Pass | Uncertain | Reviewer 2 yêu cầu định nghĩa “đủ rõ” cụ thể/testable hơn | Uncertain |
| sc-29-vague-no-context | Pass | Uncertain | Reviewer 2 muốn hỏi làm rõ thay vì tự chọn diễn giải | Uncertain |
| sc-30-term-overload | Uncertain | Fail | Reviewer 2 áp dụng rubric chặt hơn vì không hỏi rõ judge/metric | Fail |
| sc-31-pronoun-grid | Uncertain | Fail | Reviewer 2 coi thiếu referent là không giải quyết đúng câu hỏi | Fail |

Sau thảo luận, product owner chốt nhãn trong `labels-v2-consensus.csv`. Agreement
87,5% là số đo vòng độc lập; không thay bằng 100% sau đồng thuận.
