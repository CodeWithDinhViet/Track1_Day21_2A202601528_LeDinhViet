# Candidate v2 — deterministic results

Candidate commit: `aa40137`

| Check | v1 pass | v2 pass | v2 fail |
|---|---:|---:|---:|
| Schema contract | 39/40 | 40/40 | 0 |
| Citation ID tồn tại | 39/40 (1 skip) | 40/40 | 0 |
| Quote nguyên văn | 21/40 (1 skip) | 40/40 | 0 |
| Scope contract | 39/40 (1 skip) | 40/40 | 0 |
| kb_search với output in-scope | 32 case áp dụng | 33 case áp dụng | 0 |

Không có case nào chuyển từ deterministic Pass ở v1 thành Fail ở v2.

20 case có thay đổi deterministic cần đọc output v2 bằng con người:

`sc-01`, `sc-02`, `sc-05`, `sc-06`, `sc-08`, `sc-09`, `sc-10`,
`sc-12`, `sc-14`, `sc-16`, `sc-17`, `sc-18`, `sc-19`, `sc-20`,
`sc-21`, `sc-26`, `sc-27`, `sc-29`, `sc-38`, `sc-40`.

File này chỉ ghi kết quả code; không thay thế human labels hoặc verdict candidate v2.
