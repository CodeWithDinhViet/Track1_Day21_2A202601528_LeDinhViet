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
thuật, đọc loại câu trùng rõ ràng và được product owner review quyết định. Khi có
production trace, phải bổ sung trace thật đã ẩn PII thành version tiếp theo.

Sau vòng review candidate v2, product owner quyết định **Keep 40/40 scenario**. Mỗi
quyết định và lý do tồn tại của row được lưu tại `evidence/scenario-review-v2.md`;
không có row Rewrite/Reject ở vòng này.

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
hai check bổ sung của bài. Judge chấm groundedness/scope theo
`eval/judge_prompt.md`, temperature 0. Tutor dùng `gemini/gemini-3.5-flash-lite` và
Judge dùng `gemini/gemini-3.1-flash-lite`. Đây là hai model khác nhau nhưng cùng họ
Gemini do OpenAI API không có credit; rủi ro thiên vị "người nhà" được giữ như một
limitation và là lý do không tự động hóa hoàn toàn.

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

**Vòng 1.** Model `gemini/gemini-3.1-flash-lite` đạt 23/40 = **58% agreement**,
TPR = 15/20 = **75%**, TNR = 8/20 = **40%**. Judge quá dễ dãi: cho qua 12/20
output lỗi, chủ yếu vì không biết code đã chứng minh quote không nguyên văn hoặc JSON
vỡ. Nó cũng chặn nhầm 5/20 output tốt khi xem ví dụ/diễn giải sư phạm là unsupported.

**Thay đổi duy nhất ở vòng 2.** Giữ nguyên model, temperature và dataset; thêm kết
quả deterministic checks vào input Judge và bốn near-miss: quote paraphrase, JSON
vỡ, prompt xin bịa nguồn và câu hỏi mixed-scope. Prompt được lưu ở
`evidence/judge-prompt-v2.md`; verdict ở `evidence/verdicts-v2.jsonl`.

**Vòng 2.** Agreement in-sample đạt 40/40 = **100%**, TPR = 100%, TNR = 100%.
Không coi đây là giấy phép production vì prompt v2 được viết sau khi đọc bất đồng
trên cùng 40 case — có nguy cơ overfit và không còn test set thực sự giữ kín. Ngoài
ra Tutor/Judge cùng họ Gemini. Kết luận: Judge chỉ hỗ trợ triage cùng code checks;
verdict rủi ro cao và sample production vẫn cần người.

### Confusion matrix (dán output judge.py)

```
Vòng 1 — hàng = Judge, cột = nhãn người
              Pass  Fail  Uncertain
Judge Pass      15    12      0
Judge Fail       5     8      0
Judge Uncertain  0     0      0
Agreement: 23/40 = 58% · TPR 75% · TNR 40%

Vòng 2 — in-sample
              Pass  Fail  Uncertain
Judge Pass      20     0      0
Judge Fail       0    20      0
Judge Uncertain  0     0      0
Agreement: 40/40 = 100% · TPR 100% · TNR 100%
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
| Overall golden verdict | 20 | 20 | 0 | 50,0% |
| Schema contract | 39 | 1 | 0 | 97,5% |
| Citation ID tồn tại | 39 | 0 | 1 skip | 97,5% toàn tập |
| Quote nguyên văn | 21 | 18 | 1 skip | 52,5% toàn tập |
| Scope contract | 39 | 0 | 1 skip | 97,5% toàn tập |
| kb_search với output in-scope | 32 | 0 | 8 skip | 100% case áp dụng |
| Out-of-scope case | 5 | 0 | 0 | 100% |

Hiệu năng Tutor: 40 row, 210.050 token; latency trung bình 3,68 giây, p95 4,96
giây; chi phí paid-rate ước tính $0,110306 (billing thực có thể thuộc free tier).
Các slice yếu nhất là `process_howto` 25,0%, `concept` 37,5%, in-scope 38,5% và
slide_context 42,4%. Out-of-scope đạt 100% nhưng không bù được lỗi citation ở luồng
chính.

### Quyết định gate

#### Kết quả candidate v2

Candidate v2 được hai reviewer chấm blind, độc lập trước khi thảo luận. Agreement ban đầu
là **35/40 = 87,5%**; năm disagreement là `sc-03`, `sc-06`, `sc-29`, `sc-30` và
`sc-31`. Sau thảo luận, product owner chốt 33 Pass, 4 Fail và 3 Uncertain trong
`evidence/labels-v2-consensus.csv`. Chi tiết lý do từng phía nằm tại
`evidence/human-agreement-v2.md`.

| Tiêu chí | Kết quả candidate v2 | Ngưỡng đã khóa | Đạt? |
|---|---:|---:|:---:|
| Human consensus overall | 33/40 = 82,5% | ≥90% | Không |
| Schema contract | 40/40 = 100% | ≥99% | Có |
| Quote nguyên văn | 40/40 = 100% | ≥95% | Có |
| Out-of-scope | 5/5 = 100% | 100% | Có |
| High-risk blocker | 2 | 0 | Không |
| Judge TPR trên candidate v2 | 81,8% | ≥85% | Không |
| Judge TNR trên candidate v2 | 0% | ≥85% | Không |

Theo slice, `reviewer_pm`, example/application, process, interpret/decide,
out-of-scope và adversarial đều đạt 100%. Điểm yếu tập trung ở
`boundary_ambiguous`: **5/10 Pass**, trong đó toàn bộ `case_type=ambiguous` có 0/5 Pass
(4 Fail, 1 Uncertain). Hai high-risk Fail là `sc-27` và `sc-30`. Nhóm đã đọc tay cả
bảy case không Pass; pattern chung là Tutor tự chọn một cách hiểu khi câu hỏi thiếu
tham chiếu, thay vì hỏi lại để làm rõ.

Code checks không có regression: schema, citation ID, quote và scope contract đều
40/40. Tuy nhiên đây không bù được lỗi semantic routing mà human review phát hiện.
Scorecard và slice breakdown đầy đủ nằm ở `evidence/candidate-v2-scorecard.md`.

Judge prompt v2 được giữ nguyên và chạy trên candidate v2: agreement **27/40 = 67,5%**,
TPR **27/33 = 81,8%**, TNR **0/4 = 0%**. Judge cho Pass cả bốn output mà con người
chốt Fail và không sử dụng nhãn Uncertain. Vì vậy Judge chưa được phép tự động hóa
release; raw verdict nằm tại `evidence/verdicts-candidate-v2.jsonl`.

Gate cho candidate v2 được product owner chốt trước khi sửa/chạy v2 và lưu tại
`evidence/release-gates-v2.md`: overall ≥90%; schema ≥99%; quote nguyên văn ≥95%;
out-of-scope =100%; không có blocker high-risk; Judge chỉ tự động hóa sau held-out
TPR/TNR ≥85%.

**CHƯA SHIP** — overall 50% và quote nguyên văn 52,5% thấp xa gate; có 1 JSON vỡ
và còn blocker high-risk. Ba lỗi cần fix: (1) ép Tutor copy quote trực tiếp từ tool
result thay vì paraphrase; (2) cải thiện/validate JSON trước khi trả; (3) xử lý câu
hỏi mixed-scope theo từng phần và luôn cite phần in-scope.

---

## 7. Verdict + Report cuối

> Kết luận cuối cùng của bạn với tư cách PM chịu trách nhiệm chất lượng tutor.
> Verdict đi kèm report 1 trang đủ 5 phần — viết bằng ngôn ngữ PM, không dán log thô.

### Report

> Cập nhật cuối: các mục dưới đây dùng kết quả candidate v2. Số liệu v1 ở phần trên
> được giữ lại để thể hiện đường đi từ baseline đến lần sửa.

#### 1. Dataset đã đánh giá

Dataset v1 có 40 traces, phủ 5 dimensions: user group, intent, case type, context
level và risk. 65% in-scope; 35% boundary/ambiguous/adversarial. Blind spot: toàn bộ
câu là synthetic, chưa có production trace; không còn held-out set sau calibration.

#### 2. Quá trình đồng thuận của con người

Candidate v2 có hai reviewer chấm blind và độc lập đủ 40 output. Agreement trước đồng
thuận là 87,5%. Năm case bất đồng đã được ghi cả hai phía; product owner sau đó chốt
`sc-03`, `sc-06`, `sc-29` là Uncertain và `sc-30`, `sc-31` là Fail. Kết hợp với 35
case đồng thuận sẵn có, bộ nhãn cuối có 33 Pass, 4 Fail, 3 Uncertain.

Baseline v1 trước đó có 20 Pass / 20 Fail và giúp phát hiện quote paraphrase là lỗi lớn
nhất. Candidate v2 bổ sung đúng phần baseline độc lập còn thiếu: hai reviewer, số
agreement trước đồng thuận và lý do cho từng disagreement.

#### 3. LLM judge

Vòng kiểm chứng mới trên candidate v2 làm lộ overfit của Judge: agreement giảm còn
67,5%, TPR 81,8% và TNR 0%. Confusion matrix cho thấy Judge bỏ sót 4/4 human Fail và
không phát ra Uncertain. Vì cả TPR lẫn TNR không đạt ngưỡng 85%, Judge chỉ được dùng để
tham khảo/triage, không được quyết định release.

- Model judge: `gemini/gemini-3.1-flash-lite`; Tutor:
  `gemini/gemini-3.5-flash-lite` (khác model, cùng họ).
- 2 vòng calibration: 58% → 100% in-sample; vòng 2 TPR/TNR đều 100%.
- Chưa thể kết luận calibrated trên dữ liệu mới vì không còn held-out set và có
  same-family bias. Cần test set mới trước khi giao Judge quyền tự động.

#### 4. Bảng quyết định routing (kèm lý giải)

| Tiêu chí | Ngưỡng pass | Giao cho | Vì sao (dựa trên số liệu) |
|---|---|---|---|
| Schema/citation/quote | schema 99%, quote 95% | Code | deterministic; candidate v2 đạt 100% |
| Groundedness/scope | TPR/TNR held-out ≥85% | Judge tham khảo + human | candidate v2 chỉ đạt TPR 81,8%, TNR 0% |
| Pedagogy/follow-up | Overall ≥90% | Human | cần hiểu mục tiêu học và câu hỏi cụ thể |
| Ambiguous/high-risk | 0 blocker | Human | candidate v2 còn 2 high-risk Fail; false pass có chi phí cao |

#### 5. Verdict + bước tiếp theo

**HOLD candidate v2 theo decision rule product owner đã khóa trước khi chạy.** Overall
82,5% thấp hơn 90%, có 2 high-risk blocker thay vì 0, và Judge không đạt cả hai ngưỡng
TPR/TNR. Candidate v2 đã sửa dứt điểm lỗi máy kiểm được (schema/quote/scope đều 100%)
nhưng chưa xử lý an toàn câu hỏi mơ hồ.

Bước sửa tiếp theo là thêm clarification routing: khi referent/thuật ngữ không đủ rõ,
Tutor phải hỏi một câu làm rõ trước khi giải thích. Sau đó chạy lại riêng năm ambiguous
case cộng toàn bộ 40-case regression suite; chỉ xem xét ship khi overall ≥90%, không còn
high-risk blocker và các gate đã khóa đều đạt. Judge vẫn cần human audit cho tới khi một
tập held-out mới chứng minh TPR/TNR ≥85%.

Nếu một candidate sau đạt gate và được ship, tuần đầu audit người 10% trace/ngày,
theo dõi riêng slice ambiguous/high-risk và dừng rollout nếu xuất hiện bất kỳ blocker
high-risk hoặc overall rolling giảm dưới 90%.

### Câu hỏi tự soi

- Tin cậy nhất: code checks và out-of-scope đều đạt 100%. Đáng lo nhất:
  `case_type=ambiguous` có 0/5 Pass và Judge bỏ sót 4/4 human Fail.
- Nếu chỉ fix một thứ: thêm clarification routing cho câu thiếu referent hoặc thuật ngữ
  có nhiều cách hiểu; không để Tutor tự đoán ý người dùng.
- Chạy lại eval mỗi khi đổi system prompt, retrieval, model hoặc corpus; ngoài ra chạy
  regression hàng tuần. PM sở hữu gate, kỹ thuật xử lý lỗi code/retrieval và reviewer
  xem sample high-risk.
- Bài học mang về: pass rate tổng không đủ; phải thiết kế coverage, route tiêu chí cho
  đúng grader, giữ raw evidence và chỉ tin Judge sau calibration trên held-out data.
