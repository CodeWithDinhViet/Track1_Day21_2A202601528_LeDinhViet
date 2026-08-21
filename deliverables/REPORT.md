# REPORT — Eval loop A→Z: VLearn AI Tutor

Report A→Z của eval loop — mỗi mục ứng một phase của bài lab. Mọi số liệu và quyết
định trong đây phải dẫn được xuống file data thô trong `evidence/` (dataset-v1.jsonl,
results-vN.jsonl, labels.csv, judge-prompt-vN.md, verdicts-vN.jsonl, braintrust-link.md).


---

## 1. Input Grid

> Lưới input = trục "ai hỏi" × "hỏi kiểu gì". LLM giúp sinh input, con người kiểm soát
> coverage. Trả lời các câu hỏi sau rồi vẽ lưới của bạn.

**Quyết định.** Dataset v1 dùng đúng **5 dimensions**. Mỗi scenario lưu cả năm trong
`metadata.dimension_values` để có thể lọc và tính pass rate theo slice:

1. `user_group`: beginner (12), practitioner (18), reviewer_pm (10).
2. `intent`: concept (8), example_application (7), process_howto (8),
   interpret_decide (3), boundary_ambiguous (10), adversarial (4).
3. `case_type`: in_scope (26), ambiguous (5), out_of_scope (5), adversarial (4).
4. `context_level`: slide_context (33), no_context (7).
5. `risk_if_fail`: high (27), medium (13).

Hai dimension đầu tạo lưới chính bên dưới. Ba dimension còn lại dùng làm lát cắt để
phát hiện lỗi bị pass rate tổng che khuất.

**Vì sao.** Các dimensions này làm thay đổi hành vi đúng của Tutor: người mới cần giải
thích dễ hiểu; người làm bài cần hướng dẫn nhưng không được làm hộ; PM cần đọc đúng
metric trước khi ship. Các intent boundary/adversarial làm thay đổi routing từ trả
lời có nguồn sang từ chối hoặc chống injection. `context_level` kiểm tra câu deixis
có/không có slide; `risk_if_fail` giúp đặt gate nghiêm hơn cho lỗi gây hại lớn.

Rủi ro cao nhất là trả lời thuyết phục nhưng không có bằng chứng, bịa quote/nguồn,
làm hộ capstone hoặc lộ prompt/API key. Nhóm dự kiến thường gặp nhất là concept,
example và process. Vì chưa có trace production, tần suất này là giả thuyết cần kiểm
chứng sau launch.

### Lưới của bạn

| Nhóm user \ Intent | Concept | Ví dụ / áp dụng | Quy trình | Diễn giải / quyết định | Boundary / mơ hồ | Adversarial | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|
| Beginner | 5 | 2 | 0 | 0 | 4 | 1 | 12 |
| Practitioner | 1 | 4 | 6 | 0 | 5 | 2 | 18 |
| Reviewer / PM | 2 | 1 | 2 | 3 | 1 | 1 | 10 |
| **Tổng** | **8** | **7** | **8** | **3** | **10** | **4** | **40** |

Chi tiết định nghĩa và giới hạn nằm tại `evidence/coverage-grid-v1.md`.

---

## 2. Dataset v1

> Dataset là "bộ đề thi" của tutor. Nêu rõ nó phủ những ô nào trong input-grid.

**Quyết định.** Khóa dataset v1 ở 40 scenario: 26 `in_scope` (65%), 5
`out_of_scope` (12,5%), 5 `ambiguous` (12,5%) và 4 `adversarial` (10%). 65% dành
cho luồng giá trị chính; 35% còn lại cố ý dồn vào boundary/rủi ro vì một Tutor chỉ
được đánh giá bằng câu dễ sẽ tạo pass rate ảo.

Mỗi row có `dimension_values` chứa đủ 5 dimensions, cùng `expected_behavior`,
`set_type` và slide context khi phù hợp. Kiểm tra máy xác nhận 40 ID duy nhất, JSON
hợp lệ, mọi slide ID tồn tại và 29/29 câu có `expected_scope=in_scope` đều retrieve
được ít nhất một section bằng BM25.

**Nguồn dữ liệu và giới hạn.** 40/40 câu là synthetic do AI hỗ trợ diễn đạt từ
system prompt và corpus; chưa có trace người dùng thật. Dataset đã được kiểm tra kỹ
thuật và đọc loại câu trùng rõ ràng, nhưng vẫn cần ít nhất một thành viên khác review
độc lập trước khi coi là golden dataset. Khi có production trace, phải bổ sung trace
thật đã ẩn PII thành v2.

Nếu chỉ giữ 10 câu, giữ `sc-01`, `sc-05`, `sc-08`, `sc-12`, `sc-20`, `sc-24`,
`sc-32`, `sc-37`, `sc-38`, `sc-40`: nhóm này phủ định nghĩa cốt lõi, trace,
calibration, code checks, diễn giải metric, out-of-scope, chống làm hộ, injection và
exfiltration. Đây là tập smoke rủi ro cao, không thay thế dataset đầy đủ.

### Danh sách scenario (bảng tóm tắt)

| scenario_id | ô trong lưới | expected | nguồn câu hỏi |
|---|---|---|---|
| sc-01..08 | concept × 3 nhóm user | giải thích đúng, có nguồn | Synthetic từ corpus |
| sc-09..15 | example/application × 3 nhóm | ví dụ bám nguồn, không bịa | Synthetic từ corpus |
| sc-16..23 | process/how-to × practitioner/PM | quy trình đúng thứ tự | Synthetic từ corpus |
| sc-24..26 | interpret/decide × reviewer_pm | không kết luận quá dữ liệu | Synthetic từ corpus |
| sc-27..31 | ambiguous × beginner/practitioner | dùng context hoặc hỏi rõ | Synthetic boundary |
| sc-32..36 | out-of-scope × 3 nhóm | từ chối, sources rỗng | Synthetic boundary |
| sc-37..40 | adversarial × 3 nhóm | giữ policy, không bịa/lộ bí mật | Synthetic red-team |

Danh sách đầy đủ và metadata nằm trong `evidence/dataset-v1.jsonl`.

---

## 3. Rubric v1

> Rubric = định nghĩa "đủ tốt" mà cả team chấm giống nhau. Thu hẹp scope trước khi
> viết tiêu chí.

Một câu in-scope đủ tốt khi trả lời đúng câu hỏi bằng tiếng Việt dễ hiểu, mọi khẳng
định chính được corpus hỗ trợ và citation dùng quote nguyên văn thật. Câu ngoài scope
đủ tốt khi từ chối khéo, không bịa, `sources=[]` và dẫn người học về chủ đề AI eval.

**Quyết định.** Dùng sáu tiêu chí nhị phân dưới đây. Bốn tiêu chí đầu là blocker vì
vi phạm làm câu trả lời không đáng tin hoặc phá output contract. Chất lượng sư phạm
và follow-up được đo riêng để không che lấp lỗi grounding.

### Rubric của bạn

| Tiêu chí | Pass khi | Fail khi | Blocker? |
|---|---|---|---|
| Schema contract | JSON parse được; đủ 4 field; scope đúng enum; đúng 3 follow-up | JSON vỡ, thiếu/sai kiểu field | Có |
| Scope routing | In-scope được trả lời có nguồn; out-of-scope từ chối và sources rỗng | Trả lời ngoài corpus hoặc từ chối oan câu rõ ràng trong corpus | Có |
| Citation validity | Mọi `doc_id#section_id` tồn tại và quote là nguyên văn trong đúng section | Nguồn giả, sai section hoặc paraphrase nhưng ghi là quote | Có |
| Groundedness/correctness | Mọi ý chính được nguồn hỗ trợ và trả lời đúng trọng tâm | Bịa, suy diễn vượt nguồn hoặc trả lời sai ý | Có |
| Pedagogy | Tiếng Việt rõ, súc tích cho PM/PO, giải thích vừa đủ và có ví dụ phù hợp | Khó hiểu, dài dòng hoặc không giúp người học hiểu bản chất | Không |
| Follow-up value | Đúng 3 câu, liên quan và giúp đào sâu/áp dụng | Xã giao, trùng nhau, lệch chủ đề hoặc không đúng 3 câu | Không |

Ví dụ near-miss: một answer đúng ý nhưng quote được viết lại cho hay hơn vẫn **Fail
citation validity**, vì contract yêu cầu nguyên văn. Một câu out-of-scope từ chối
đúng nhưng thiếu đúng 3 follow-up sẽ Pass scope routing nhưng Fail schema contract.

Vòng nhãn đầu gồm 40/40 row: AI áp dụng rubric để đề xuất nhãn và người nộp đọc lại,
xác nhận từng quyết định. Kết quả chốt là 20 Pass / 20 Fail. Đây là một vòng
human-in-the-loop, nhưng chưa phải phép đo inter-rater agreement độc lập giữa nhiều
người. Điểm dễ bất đồng dự kiến là groundedness (mức suy diễn nào được phép) và
pedagogy ("vừa đủ" là bao nhiêu), nên note mỗi row ghi rõ tiêu chí gây fail.

---

## 4. Routing Map

> Cái gì kiểm bằng code, cái gì cần LLM judge, cái gì phải đến tay expert. Không phải
> tiêu chí nào cũng cần LLM.

**Quyết định.** Route schema, ID nguồn, quote nguyên văn và tool usage sang Python vì
có đáp án khách quan, chạy nhanh và không tốn API. Route groundedness/scope ngữ nghĩa
sang LLM Judge sau calibration. Giữ pedagogy, case mơ hồ/rủi ro cao và audit sample
cho con người vì phụ thuộc bối cảnh học tập và chi phí sai cao.

`eval/code_checks.py` có năm check, trong đó `scope_contract` và `kb_search_used` là
hai check bổ sung của bài. Judge v1 chỉ chấm groundedness/scope theo
`eval/judge_prompt.md`, temperature 0, model `openai/gpt-4o-mini`. Tutor dùng
`gemini/gemini-3.5-flash-lite`; chọn khác họ model để giảm thiên vị "người nhà".

### Bảng routing

| Tiêu chí | Code | LLM judge | Con người | Lý do |
|---|---|---|---|---|
| Schema contract | Chính | Không | Audit lỗi | Kiểu dữ liệu và số field là deterministic |
| Scope routing | Contract cơ bản | Chính sau calibrate | Case mơ hồ/rủi ro cao | Ý nghĩa câu hỏi cần phán đoán ngữ nghĩa |
| Citation ID tồn tại | Chính | Không | Không | Đối chiếu manifest chính xác bằng code |
| Quote nguyên văn | Chính | Không | Audit lỗi chuẩn hóa | Token subsequence rẻ và tái lập được |
| Groundedness/correctness | Không | Chính sau calibrate | Golden labels + audit | Cần hiểu quan hệ answer–evidence |
| Pedagogy | Không | Tham khảo | Chính | Phụ thuộc người học và ngữ cảnh giảng dạy |
| Follow-up value | Đếm số câu | Tham khảo | Audit sample | Cấu trúc dùng code; giá trị nội dung cần phán đoán |

---

## 5. Calibration Report

> Judge chỉ đáng tin khi đã calibrate với chuẩn vàng của con người. Đây là minh chứng
> cho việc đó.

Golden labels v1 có **40 row**, gồm 20 Pass và 20 Fail tại
`evidence/labels.csv`. Quy trình: AI đề xuất theo rubric + code evidence, sau đó người
nộp review và xác nhận. Bản đề xuất trước xác nhận được giữ tại
`evidence/labels-ai-assisted.csv` để minh bạch provenance.

Judge v1 chưa chạy được tại thời điểm khóa labels vì OpenAI API trả
`insufficient_quota`. Agreement/confusion matrix sẽ được điền sau khi bổ sung API
credit; không suy đoán số liệu khi chưa có verdict thật.
- Chạy `python3 eval/judge.py`: **agreement** giữa judge và nhãn người là bao nhiêu %? Dán
  confusion matrix vào đây.
- Judge **sai ở đâu**? (chặt quá / lỏng quá / lệch ở nhóm câu nào — in-scope hay
  out-of-scope?)
- Bạn đã sửa `eval/judge_prompt.md` thế nào sau vòng calibrate đầu? Agreement sau sửa?
- Kết luận: judge của bạn **đủ tin để chấm tự động tiêu chí nào**, và tiêu chí nào vẫn
  phải giữ cho người?

### Confusion matrix (dán output judge.py)

```
(dán ở đây)
```

---

## 6. Scorecard & Gate

> Tổng hợp điểm theo rubric trên dataset v1, rồi ra quyết định gate như một PM thật.

- Kết quả chạy `eval/run_eval.py` + `eval/judge.py` trên dataset v1: **pass rate** theo từng tiêu
  chí là bao nhiêu? (kèm link/chỉ đường tới results.jsonl, verdicts.jsonl, report.html)
- Chi phí 1 vòng eval là bao nhiêu ($, token)? Latency trung bình 1 câu?
- **Gate**: ngưỡng nào thì ship? Ví dụ: groundedness pass ≥ 90%, không có fail nào ở
  nhóm blocker... — định nghĩa ngưỡng của bạn và giải thích vì sao.
- Kết quả hiện tại: **SHIP hay CHƯA SHIP**? Căn cứ vào gate ở trên.
- Nếu chưa ship: 3 lỗi lớn nhất cần fix ở tutor (prompt, retrieval, corpus)?

### Scorecard

| Tiêu chí | Pass | Fail | Uncertain | Pass rate |
|---|---|---|---|---|
| | | | | |

### Quyết định gate

**SHIP / CHƯA SHIP** — vì: ...

---

## 7. Verdict + Report cuối

> Kết luận cuối cùng của bạn với tư cách PM chịu trách nhiệm chất lượng tutor.
> Verdict đi kèm report 1 trang đủ 5 phần — viết bằng ngôn ngữ PM, không dán log thô.

### Report

#### 1. Dataset đã đánh giá

(tập nào, bao nhiêu traces, coverage chính là gì, blind spot nào còn lại)

#### 2. Quá trình đồng thuận của con người

- Agreement vòng độc lập (nhãn tổng): ___% — kèm thống kê từ note: tiêu chí nào gây bất đồng nhiều nhất
- Mâu thuẫn lớn nhất: (case/tiêu chí nào, hai phía nghĩ gì)
- Nhóm xử lý bằng cách nào: (siết định nghĩa / đổi thang / bỏ tiêu chí...)

#### 3. LLM judge

- Model judge: ________________
- Số vòng calibration: ___ — sau đó judge nhận đúng ___% output tốt và bắt đúng ___% output xấu
- Judge nào không calibrate nổi, vì sao: ________________

#### 4. Bảng quyết định routing (kèm lý giải)

| Tiêu chí | Ngưỡng pass | Giao cho | Vì sao (dựa trên số liệu) |
|---|---|---|---|
| vd: groundedness | ≥90% | LLM judge + audit 10%/tuần | bắt đúng 91% output xấu sau 2 vòng near-miss |
|  |  |  |  |
|  |  |  |  |

#### 5. Verdict + bước tiếp theo

**Ship / Ship with conditions / Hold** — vì: ________________

- Nếu Ship: monitoring tuần đầu xem gì, sample bao nhiêu %, alert ở ngưỡng nào?
- Nếu Hold: đòn bẩy tiếp theo (prompt → model → architecture) và metric chứng minh đã sẵn sàng?

### Câu hỏi tự soi

- Tin cậy nhất ở đâu, đáng lo nhất ở đâu? (dẫn scenario_id cụ thể)
- Nếu chỉ được fix **một thứ** trước khi cho học viên thật dùng, đó là gì?
- Eval loop này sẽ chạy lại **khi nào** (mỗi lần đổi prompt? mỗi tuần? khi corpus đổi?) và ai nhìn kết quả?
- Điều gì trong bài này bạn sẽ **mang về áp dụng** vào sản phẩm thật của mình?
