"""Chấm results.jsonl bằng LLM judge -> verdicts.jsonl, rồi đối chiếu labels.csv.

Cách dùng (chạy từ root repo):
  python3 eval/judge.py                # chấm tất cả các row
  python3 eval/judge.py sc-01 sc-03    # chỉ chấm các scenario_id được chọn
Judge dùng prompt trong eval/judge_prompt.md (placeholder {{input}} {{answer}} {{sources}}).
Model judge mặc định khác model tutor (EVAL_JUDGE_MODEL, mặc định openai/gpt-4o-mini)
để tránh tự chấm chéo cùng một model.
"""
import csv, json, os, sys, time
from pathlib import Path

# tutor.py nằm ở tutor/ (khu vực sản phẩm) — thêm vào sys.path để import được
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tutor"))

import tutor
import tracing
import code_checks

# --- Tracing (tuỳ chọn): Braintrust hoặc LangSmith, log mỗi verdict thành 1 trace
_tracer = tracing.init_tracer()

JUDGE_MODEL = os.environ.get("EVAL_JUDGE_MODEL", "openai/gpt-4o-mini")

# judge_prompt.md nằm cạnh file này trong eval/ — resolve theo __file__, không theo cwd
PROMPT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "judge_prompt.md")

_SECTIONS = tutor.load_corpus()
_VALID_IDS = {(s["doc_id"], s["section_id"]) for s in _SECTIONS}
_SECTION_TOKENS = {(s["doc_id"], s["section_id"]): tutor.tokens(s["text"])
                   for s in _SECTIONS}

def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def read_labels(path="labels.csv"):
    """labels.csv: scenario_id,label,note — chỉ lấy dòng có label."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {r["scenario_id"]: r["label"].strip().lower()
                for r in csv.DictReader(f) if r.get("label", "").strip()}

def build_judge_prompt(rec, template):
    """Nhồi input/answer/sources của 1 row vào template.
    Nếu row có slide context thì gắn vào input — judge phải chấm theo đúng
    bối cảnh học viên đang đứng ở slide nào."""
    input_text = rec.get("input", "")
    if rec.get("slide"):
        input_text = tutor.format_slide_context(rec["slide"]).strip() + "\n" + input_text
    answer = json.dumps(rec.get("output"), ensure_ascii=False, indent=2)
    sources = json.dumps(rec.get("output", {}).get("sources", []),
                         ensure_ascii=False, indent=2)
    checks = []
    for name, fn, arg in [
        ("schema_valid", code_checks.check_schema, None),
        ("citation_exists", code_checks.check_citation_exists, _VALID_IDS),
        ("quote_verbatim", code_checks.check_quote_verbatim, _SECTION_TOKENS),
        ("scope_contract", code_checks.check_scope_contract, None),
        ("kb_search_used", code_checks.check_kb_search_used, None),
    ]:
        ok, reason = fn(rec, arg) if arg is not None else fn(rec)
        checks.append({"check": name,
                       "result": "skip" if ok is None else "pass" if ok else "fail",
                       "reason": reason})
    code_evidence = json.dumps(checks, ensure_ascii=False, indent=2)
    return (template.replace("{{input}}", input_text)
                    .replace("{{answer}}", answer)
                    .replace("{{sources}}", sources)
                    .replace("{{code_checks}}", code_evidence))

def judge_row(rec, template):
    prompt = build_judge_prompt(rec, template)
    data, latency = tutor.chat([{"role": "user", "content": prompt}],
                               model=JUDGE_MODEL, max_tokens=500)
    content = data["choices"][0]["message"]["content"]
    out = tutor.parse_json_content(content)
    return {"scenario_id": rec["scenario_id"], "verdict": out.get("verdict", "uncertain"),
            "score": out.get("score"), "rationale": out.get("rationale", ""),
            "issues": out.get("issues", []), "raw_content": content,
            "usage": data.get("usage", {}), "latency_s": round(latency, 2)}

def print_confusion(verdicts, labels):
    """Ma trận nhầm lẫn judge (hàng) vs nhãn người (cột) + tỉ lệ đồng thuận."""
    classes = ["pass", "fail", "uncertain"]
    pairs = [(v["verdict"], labels[v["scenario_id"]])
             for v in verdicts if v["scenario_id"] in labels]
    if not pairs:
        print("\nlabels.csv chưa có nhãn nào trùng scenario_id -> chưa tính được agreement.")
        print("Mở report.html, gán nhãn rồi bấm 'Export labels.csv' để có nhãn người.")
        return
    print("\nConfusion matrix (hàng = judge, cột = nhãn người):")
    print("%10s | %s" % ("", " ".join("%9s" % c for c in classes)))
    for cj in classes:
        row = [sum(1 for v, h in pairs if v == cj and h == ch) for ch in classes]
        print("%10s | %s" % (cj, " ".join("%9d" % x for x in row)))
    agree = sum(1 for v, h in pairs if v == h)
    print("Agreement: %d/%d = %.0f%%" % (agree, len(pairs), 100.0 * agree / len(pairs)))

def main():
    results = read_jsonl("results.jsonl")
    if not results:
        sys.exit("Không thấy results.jsonl — chạy python3 eval/run_eval.py trước.")
    if not tutor.get_api_key(JUDGE_MODEL):
        sys.exit("Chưa có API key cho judge model %s — xem .env.example." % JUDGE_MODEL)
    chosen = set(sys.argv[1:])
    rows = [r for r in results if not chosen or r["scenario_id"] in chosen]
    rows = [r for r in rows if "output" in r]  # bỏ row lỗi, không có gì để chấm
    template = open(PROMPT_PATH, encoding="utf-8").read()
    print("Chấm %d row bằng judge %s ..." % (len(rows), JUDGE_MODEL))

    verdicts = []
    row_delay = float(os.environ.get("EVAL_JUDGE_DELAY_SECONDS", "0"))
    max_retries = int(os.environ.get("EVAL_JUDGE_RETRIES", "2"))
    verdict_file = open("verdicts.jsonl", "w", encoding="utf-8")
    try:
        for i, rec in enumerate(rows, 1):
            print("[%d/%d] %s ... " % (i, len(rows), rec["scenario_id"]), end="", flush=True)
            for attempt in range(max_retries + 1):
                try:
                    v = judge_row(rec, template)
                    _tracer.log_run(
                        name="judge-run",
                        inputs={"scenario_id": rec["scenario_id"],
                                "judge_model": JUDGE_MODEL},
                        outputs={"verdict": v["verdict"],
                                 "rationale": v.get("rationale", "")},
                        metrics={**{k: x for k, x in v.get("usage", {}).items()
                                    if isinstance(x, (int, float))},
                                 "latency_s": v.get("latency_s", 0)},
                    )
                    print(v["verdict"])
                    break
                except Exception as e:
                    if "429" in str(e) and attempt < max_retries:
                        wait_s = max(row_delay, 20) * (attempt + 1)
                        print("429; chờ %.0fs rồi thử lại ... " % wait_s,
                              end="", flush=True)
                        time.sleep(wait_s)
                        continue
                    v = {"scenario_id": rec["scenario_id"], "verdict": "uncertain",
                         "error": str(e)}
                    print("LỖI: %s" % e)
                    break
            verdicts.append(v)
            verdict_file.write(json.dumps(v, ensure_ascii=False) + "\n")
            verdict_file.flush()
            if row_delay and i < len(rows):
                time.sleep(row_delay)
    finally:
        verdict_file.close()
    print("Ghi %d verdict vào verdicts.jsonl" % len(verdicts))
    if _tracer.backend:
        _tracer.flush()
        print("Đã log %d trace judge lên %s." % (len(verdicts), _tracer.backend))
    print_confusion(verdicts, read_labels())

if __name__ == "__main__":
    main()
