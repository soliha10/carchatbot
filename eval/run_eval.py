import argparse
import json
import re
import statistics
import time
import uuid
from datetime import datetime
from pathlib import Path

from app.agent.agent import stream_answer
from app.agent.memory import forget
from app.agent.guard import unsupported_numbers
from app.agent.rewriter import detect_language
from app.config import settings

EVAL_DIR = Path(__file__).parent
GOLDEN = EVAL_DIR / "golden.jsonl"
RESULTS_DIR = EVAL_DIR / "results"


def load_cases(ids: list[str] | None, limit: int | None) -> list[dict]:
    cases = [json.loads(line) for line in GOLDEN.read_text(encoding="utf-8").splitlines() if line.strip()]
    if ids:
        cases = [c for c in cases if c["id"] in ids]
    return cases[:limit] if limit else cases


def prose_only(text: str) -> str:
    lines = [line for line in text.splitlines()
             if not line.lstrip().startswith("|") and "http" not in line]
    prose = re.sub(r"\[([^\]]*)\]\([^)]*\)|https?://\S+", " ", "\n".join(lines))
    return prose if prose.strip() else text


def run_case(case: dict) -> dict:
    started = time.perf_counter()
    answer, called, tool_texts, args_texts = "", [], [], []
    retries, replaced, error = 0, False, None
    thread_id = str(uuid.uuid4())
    for earlier in case.get("history", []):
        for _ in stream_answer(earlier, thread_id=thread_id):
            pass
    try:
        for event in stream_answer(case["q"], thread_id=thread_id):
            kind = event["type"]
            if kind == "token":
                answer += event["text"]
            elif kind == "tool_call":
                called.append(event["tool"])
                args_texts.append(json.dumps(event["args"], ensure_ascii=False))
            elif kind == "tool_result":
                tool_texts.append(event["content"])
            elif kind == "retry":
                retries += 1
                answer = ""
            elif kind == "replace":
                replaced = True
                answer = event["text"]
    except Exception as e:
        error = f"{type(e).__name__}: {e}"

    forget(thread_id)
    seconds = round(time.perf_counter() - started, 1)
    allowed = " ".join([case["q"], *tool_texts, *args_texts])
    bad_numbers = unsupported_numbers(answer, allowed)
    return {
        "id": case["id"],
        "q": case["q"],
        "lang": case["lang"],
        "expect_tools": case["expect_tools"],
        "called": called,
        "tool_ok": set(case["expect_tools"]) <= set(called),
        "answer_lang": detect_language(prose_only(answer)) if answer else None,
        "lang_ok": bool(answer) and detect_language(prose_only(answer)) == case["lang"],
        "guard_retries": retries,
        "guard_replaced": replaced,
        "unsupported_numbers": bad_numbers,
        "seconds": seconds,
        "error": error,
        "answer": answer,
    }


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    k = (len(ordered) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(ordered) - 1)
    return round(ordered[lo] + (ordered[hi] - ordered[lo]) * (k - lo), 1)


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    latencies = [r["seconds"] for r in rows if not r["error"]]
    return {
        "cases": n,
        "tool_accuracy": sum(r["tool_ok"] for r in rows) / n,
        "language_accuracy": sum(r["lang_ok"] for r in rows) / n,
        "raw_hallucination_rate": sum(r["guard_retries"] > 0 for r in rows) / n,
        "final_hallucination_rate": sum(bool(r["unsupported_numbers"]) for r in rows) / n,
        "guard_redacted": sum(r["guard_replaced"] for r in rows),
        "errors": sum(bool(r["error"]) for r in rows),
        "latency_p50": round(statistics.median(latencies), 1) if latencies else 0.0,
        "latency_p95": percentile(latencies, 0.95),
    }


def markdown(summary: dict, rows: list[dict], model: str, date: str) -> str:
    pct = lambda x: f"{x * 100:.0f}%"
    lines = [
        f"# CarBot eval — {date}",
        "",
        f"Model: `{model}` · savollar: {summary['cases']}",
        "",
        "| Metrika | Natija | Maqsad |",
        "|---|---|---|",
        f"| Tool tanlash aniqligi | {pct(summary['tool_accuracy'])} | ≥ 80% |",
        f"| Javob tili to'g'ri | {pct(summary['language_accuracy'])} | ≥ 90% |",
        f"| To'qilgan raqam (guard'gacha) | {pct(summary['raw_hallucination_rate'])} | — |",
        f"| To'qilgan raqam (yakuniy javobda) | {pct(summary['final_hallucination_rate'])} | ≈ 0% |",
        f"| Guard tahrir qilgan javoblar | {summary['guard_redacted']} | — |",
        f"| Xatolar | {summary['errors']} | 0 |",
        f"| Kechikish p50 / p95 | {summary['latency_p50']} s / {summary['latency_p95']} s | — |",
        "",
        "| ID | Tool | Til | Guard | s | Chaqirilgan toollar |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        guard = "tahrir" if r["guard_replaced"] else (f"{r['guard_retries']}x" if r["guard_retries"] else "—")
        lines.append(
            f"| {r['id']} | {'✅' if r['tool_ok'] else '❌'} | {'✅' if r['lang_ok'] else '❌'} "
            f"| {guard} | {r['seconds']} | {', '.join(r['called']) or '—'} |"
        )
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", help="faqat shu savollar")
    ap.add_argument("--limit", type=int, help="birinchi N ta savol")
    args = ap.parse_args()

    cases = load_cases(args.ids, args.limit)
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    RESULTS_DIR.mkdir(exist_ok=True)
    raw_path = RESULTS_DIR / f"{stamp}.jsonl"

    rows = []
    with raw_path.open("w", encoding="utf-8") as f:
        for i, case in enumerate(cases, 1):
            row = run_case(case)
            rows.append(row)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            status = "ok" if row["tool_ok"] and row["lang_ok"] and not row["unsupported_numbers"] else "FAIL"
            print(f"[{i}/{len(cases)}] {row['id']}: {status} ({row['seconds']} s, {', '.join(row['called']) or '-'})",
                  flush=True)

    summary = summarize(rows)
    report = markdown(summary, rows, settings.llm_model, stamp)
    (RESULTS_DIR / f"{stamp}.md").write_text(report, encoding="utf-8")
    (RESULTS_DIR / "latest.md").write_text(report, encoding="utf-8")
    print("\n" + report)


if __name__ == "__main__":
    main()
