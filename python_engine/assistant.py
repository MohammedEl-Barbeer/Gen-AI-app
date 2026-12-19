import json
import re
import sys
import traceback

from analytics import get_student_summary
from cost_tracker import check_quota_before_call, get_usage_summary, load_policy, record_usage
from docs_rag import search_docs


def approx_tokens(text: str) -> int:
    return max(1, len(text or "") // 4)


def strip_markup_noise(text: str) -> str:
    cleaned = str(text or "")
    cleaned = re.sub(r"(?m)^\s*#{1,6}\s*", "", cleaned)
    cleaned = cleaned.replace("**", "").replace("__", "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def parse_course_row(text: str) -> dict | None:
    parts = [p.strip() for p in str(text or "").split("|") if p.strip()]
    if len(parts) < 3 or not re.match(r"^[A-Z]{2,4}\d{3}$", parts[0]):
        return None
    return {
        "code": parts[0],
        "name_ar": parts[1],
        "name_en": parts[2] if len(parts) > 2 else "",
        "credits": parts[3] if len(parts) > 3 else "",
        "prereq": parts[4] if len(parts) > 4 else "",
        "dept": parts[5] if len(parts) > 5 else "",
    }


def extract_focused_sentence(text: str, query: str) -> str:
    cleaned = strip_markup_noise(text)
    segments = [s.strip(" -•") for s in re.split(r"(?<=[.!?؟])\s+|\s+-\s+", cleaned) if s.strip(" -•")]
    q_tokens = [t for t in re.findall(r"[a-zA-Z0-9_\u0600-\u06FF]+", (query or "").lower()) if len(t) > 1]

    matched_segments = []
    for seg in segments:
        seg_low = seg.lower()
        if any(tok in seg_low for tok in q_tokens):
            matched_segments.append(seg)

    chosen = matched_segments[:2] if matched_segments else segments[:2]
    joined = "؛ ".join(chosen) if chosen else cleaned
    return joined[:340]


def build_regulations_summary(query: str, sources: list[dict]) -> dict:
    first_text = sources[0].get("text", "") if sources else ""
    parsed = parse_course_row(first_text)

    if parsed:
        lines = [
            f"المقرر {parsed['name_ar']} ({parsed['code']}) يعتمد {parsed['credits'] or 'وفق اللائحة'} ساعات معتمدة."
        ]
        if parsed["name_en"]:
            lines.append(f"الاسم الإنجليزي: {parsed['name_en']}.")
        if parsed["prereq"]:
            lines.append(f"المتطلب السابق: {parsed['prereq']}.")
        if parsed["dept"]:
            lines.append(f"التخصص أو القسم: {parsed['dept']}.")
        summary_text = "\n".join(lines)
        result_type = "course_record"
    else:
        focused = extract_focused_sentence(first_text, query)
        summary_text = f"بحسب اللائحة المعتمدة: {focused}"
        result_type = "regulation_excerpt"

    return {
        "type": result_type,
        "text": summary_text,
        "evidence_count": len(sources),
    }


def run_assistant(mode: str = "regulations", query: str = "") -> dict:
    mode = (mode or "regulations").strip().lower()
    query = (query or "").strip()
    if not query:
        raise ValueError("يرجى كتابة السؤال أو كود المقرر أولاً.")

    allowed, reason = check_quota_before_call()
    if not allowed:
        return {
            "mode": mode,
            "status": "quota_blocked",
            "summary_card": {"type": "blocked", "text": reason, "evidence_count": 0},
            "answer": reason,
            "sources": [],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "cost_usd": 0.0},
            "summary": get_usage_summary()["today"],
        }

    policy = load_policy()
    prompt_est = approx_tokens(query) + 40

    if mode == "student":
        record = get_student_summary(query)
        if not record.get("found"):
            msg = "لا يتوفر سجل مطابق لهذا الطالب ضمن البيانات التجريبية الحالية."
            usage = record_usage(query, "not_found", prompt_est, approx_tokens(msg))
            return {
                "mode": "student",
                "status": "not_found",
                "summary_card": {"type": "not_found", "text": msg, "evidence_count": 0},
                "answer": msg,
                "sources": [],
                "usage": usage,
                "summary": get_usage_summary()["today"],
            }

        msg = (
            f"الطالب {record['name']} ({record['student_id']}) ضمن برنامج {record['track']}.\n"
            f"المتوسط الحسابي: {record['average']} | التقدير: {record['grade']} | الحالة: {record['status']}.\n"
            f"الدرجات المسجلة: {', '.join(str(x) for x in record['scores'])}."
        )
        usage = record_usage(query, "matched", prompt_est, approx_tokens(msg))
        return {
            "mode": "student",
            "status": "matched",
            "summary_card": {"type": "student_record", "text": msg, "evidence_count": 0},
            "answer": msg,
            "sources": [],
            "usage": usage,
            "summary": get_usage_summary()["today"],
        }

    sources = search_docs(query, top_k=4)
    if not sources:
        msg = "لا تتوفر معلومة مطابقة لهذا الموضوع في الملفات المعتمدة حالياً."
        usage = record_usage(query, "not_found", prompt_est, approx_tokens(msg))
        return {
            "mode": "regulations",
            "status": "not_found",
            "summary_card": {"type": "not_found", "text": msg, "evidence_count": 0},
            "answer": msg,
            "sources": [],
            "usage": usage,
            "summary": get_usage_summary()["today"],
        }

    max_chars = int(policy["max_tokens_per_request"]) * 4
    trimmed_sources = []
    used = 0
    for s in sources:
        clean_s = dict(s)
        clean_s["text"] = strip_markup_noise(s.get("text", ""))
        txt = clean_s["text"]
        if used + len(txt) > max_chars and trimmed_sources:
            break
        trimmed_sources.append(clean_s)
        used += len(txt)

    card = build_regulations_summary(query, trimmed_sources)
    ctx_chars = sum(len(s.get("text", "")) for s in trimmed_sources)
    usage = record_usage(
        query,
        "matched",
        approx_tokens(query) + approx_tokens(str(ctx_chars)) + 60,
        approx_tokens(card["text"]),
    )
    return {
        "mode": "regulations",
        "status": "matched",
        "summary_card": card,
        "answer": card["text"],
        "sources": trimmed_sources,
        "usage": usage,
        "summary": get_usage_summary()["today"],
    }


def main() -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw and raw.strip() else {}
        result = run_assistant(payload.get("mode", "regulations"), payload.get("query", ""))
        print(json.dumps({"ok": True, "data": result}, ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc), "trace": traceback.format_exc()}, ensure_ascii=False))


if __name__ == "__main__":
    main()