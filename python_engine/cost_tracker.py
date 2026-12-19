import json
import os
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_PATH = BASE_DIR / "data" / "index" / "policy.json"
LOG_PATH = BASE_DIR / "data" / "index" / "usage_log.json"

DEFAULT_POLICY = {
    "enabled": True,
    "max_tokens_per_request": 1200,
    "daily_token_limit": 50000,
    "daily_cost_limit_usd": 2.0,
}


def load_policy() -> dict:
    POLICY_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not POLICY_PATH.exists() or not POLICY_PATH.read_text(encoding="utf-8", errors="ignore").strip():
        POLICY_PATH.write_text(json.dumps(DEFAULT_POLICY, indent=2), encoding="utf-8")
        return dict(DEFAULT_POLICY)
    try:
        data = json.loads(POLICY_PATH.read_text(encoding="utf-8", errors="ignore"))
    except json.JSONDecodeError:
        POLICY_PATH.write_text(json.dumps(DEFAULT_POLICY, indent=2), encoding="utf-8")
        return dict(DEFAULT_POLICY)
    return {**DEFAULT_POLICY, **(data if isinstance(data, dict) else {})}


def save_policy(new_policy: dict) -> dict:
    current = load_policy()
    updated = {
        "enabled": bool(new_policy.get("enabled", current["enabled"])),
        "max_tokens_per_request": max(200, int(new_policy.get("max_tokens_per_request", current["max_tokens_per_request"]))),
        "daily_token_limit": max(1000, int(new_policy.get("daily_token_limit", current["daily_token_limit"]))),
        "daily_cost_limit_usd": max(0.05, float(new_policy.get("daily_cost_limit_usd", current["daily_cost_limit_usd"]))),
    }
    POLICY_PATH.write_text(json.dumps(updated, indent=2), encoding="utf-8")
    return updated


def load_logs() -> list[dict]:
    if not LOG_PATH.exists():
        return []
    raw = LOG_PATH.read_text(encoding="utf-8", errors="ignore").strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return []
    return data if isinstance(data, list) else []


def clear_logs() -> dict:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text("[]", encoding="utf-8")
    return {"cleared": True}


def estimate_cost_usd(prompt_tokens: int, completion_tokens: int) -> float:
    in_rate = float(os.getenv("PRICE_INPUT_PER_1M", "0.10") or 0)
    out_rate = float(os.getenv("PRICE_OUTPUT_PER_1M", "0.50") or 0)
    return round((prompt_tokens / 1_000_000) * in_rate + (completion_tokens / 1_000_000) * out_rate, 6)


def get_usage_summary() -> dict:
    policy = load_policy()
    logs = load_logs()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    today_logs = [r for r in logs if str(r.get("timestamp", "")).startswith(today)]

    prompt_sum = sum(int(r.get("prompt_tokens", 0)) for r in today_logs)
    completion_sum = sum(int(r.get("completion_tokens", 0)) for r in today_logs)
    total_sum = prompt_sum + completion_sum
    cost_sum = round(sum(float(r.get("cost_usd", 0.0)) for r in today_logs), 6)

    return {
        "policy": policy,
        "today": {
            "requests": len(today_logs),
            "prompt_tokens": prompt_sum,
            "completion_tokens": completion_sum,
            "total_tokens": total_sum,
            "cost_usd": cost_sum,
        },
        "recent_logs": list(reversed(logs[-25:])),
    }


def check_quota_before_call() -> tuple[bool, str]:
    summary = get_usage_summary()
    policy, today = summary["policy"], summary["today"]
    if not policy["enabled"]:
        return False, "الخدمة متوقفة حالياً من لوحة الإدارة."
    if today["total_tokens"] >= policy["daily_token_limit"]:
        return False, "تم بلوغ daily_token_limit لليوم."
    if today["cost_usd"] >= policy["daily_cost_limit_usd"]:
        return False, "تم بلوغ daily_cost_limit_usd لليوم."
    return True, "OK"


def record_usage(query: str, status: str, prompt_tokens: int, completion_tokens: int) -> dict:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logs = load_logs()
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "query": query[:140],
        "status": status,
        "prompt_tokens": int(prompt_tokens),
        "completion_tokens": int(completion_tokens),
        "total_tokens": int(prompt_tokens) + int(completion_tokens),
        "cost_usd": estimate_cost_usd(prompt_tokens, completion_tokens),
    }
    logs.append(entry)
    LOG_PATH.write_text(json.dumps(logs, ensure_ascii=False, indent=2), encoding="utf-8")
    return entry