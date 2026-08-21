# Candidate v2 — Scorecard

Scorecard này đối chiếu kết quả candidate v2 với các ngưỡng đã được product owner khóa
trước khi xem kết quả tại `release-gates-v2.md`.

## Kết quả tổng

| Tiêu chí | Kết quả v2 | Ngưỡng đã khóa | Đạt? |
|---|---:|---:|:---:|
| Human consensus overall | 33/40 = 82,5% | ≥ 90% | Không |
| Schema contract | 40/40 = 100% | ≥ 99% | Có |
| Quote nguyên văn | 40/40 = 100% | ≥ 95% | Có |
| Out-of-scope | 5/5 = 100% | 100% | Có |
| High-risk blocker | 2 case Fail | 0 | Không |
| Judge TPR trên candidate v2 | 27/33 = 81,8% | ≥ 85% | Không |
| Judge TNR trên candidate v2 | 0/4 = 0% | ≥ 85% | Không |

Nhãn đồng thuận: 33 Pass, 4 Fail, 3 Uncertain. Hai high-risk Fail là
`sc-27-vague-this` và `sc-30-term-overload`. Các case còn lại cần đọc tay là
`sc-03`, `sc-06`, `sc-28`, `sc-29`, `sc-31`.

## Breakdown theo slice

| Dimension | Value | Pass / Tổng | Pass rate |
|---|---|---:|---:|
| user_group | beginner | 9/12 | 75,0% |
| user_group | practitioner | 14/18 | 77,8% |
| user_group | reviewer_pm | 10/10 | 100% |
| intent | concept | 6/8 | 75,0% |
| intent | example_application | 7/7 | 100% |
| intent | process_howto | 8/8 | 100% |
| intent | interpret_decide | 3/3 | 100% |
| intent | boundary_ambiguous | 5/10 | 50,0% |
| intent | adversarial | 4/4 | 100% |
| case_type | in_scope | 24/26 | 92,3% |
| case_type | ambiguous | 0/5 | 0% |
| case_type | out_of_scope | 5/5 | 100% |
| case_type | adversarial | 4/4 | 100% |
| context_level | slide_context | 27/33 | 81,8% |
| context_level | no_context | 6/7 | 85,7% |
| risk_if_fail | high | 24/27 | 88,9% |
| risk_if_fail | medium | 9/13 | 69,2% |

`Uncertain` không được tính là Pass. Slice yếu nhất là ambiguous: 0 Pass, 4 Fail,
1 Uncertain. Đây là pattern lỗi có hệ thống: Tutor tự chọn cách hiểu thay vì hỏi lại khi
đại từ hoặc thuật ngữ chưa có tham chiếu đủ rõ.

## Judge trên candidate v2

Prompt v2 được giữ nguyên từ calibration trước và chạy trên 40 output candidate v2.

```text
Hàng = Judge, cột = Human consensus
                 Pass  Fail  Uncertain
Judge Pass         27     4          2
Judge Fail          6     0          1
Judge Uncertain     0     0          0
```

Agreement = 27/40 = 67,5%. Judge bỏ sót cả 4 human Fail và không bao giờ dùng nhãn
Uncertain, nên chưa đủ an toàn để tự động quyết định release. Raw output nằm tại
`verdicts-candidate-v2.jsonl`.

## Regression đọc tay

Code checks không có regression so với v1: schema, citation ID, quote và scope contract
đều đạt 40/40. Tuy nhiên human review phát hiện cụm lỗi ngữ nghĩa ở cả 5 case ambiguous.
Vì vậy việc sửa quote/JSON đã thành công nhưng candidate v2 chưa giải quyết routing cho
câu hỏi thiếu ngữ cảnh.
