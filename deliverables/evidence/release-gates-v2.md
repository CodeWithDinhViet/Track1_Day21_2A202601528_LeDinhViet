# Release Gates — Candidate v2

Các ngưỡng dưới đây được product owner chốt **trước khi sửa và chạy candidate v2**:

| Tiêu chí | Ngưỡng candidate v2 |
|---|---:|
| Overall pass rate | ≥ 90% |
| Schema contract | ≥ 99% |
| Quote nguyên văn | ≥ 95% |
| Out-of-scope | 100% |
| High-risk blocker | 0 |
| Judge held-out TPR | ≥ 85% |
| Judge held-out TNR | ≥ 85% |

Quy tắc quyết định: chỉ Ship/Ship with conditions khi tất cả blocker gate đạt. Nếu
một gate không đạt, verdict mặc định là Hold và phải ghi rõ lỗi ưu tiên cùng metric
chứng minh sau lần sửa tiếp theo.
