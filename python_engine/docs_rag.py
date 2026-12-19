import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_PATH = BASE_DIR / "data" / "index" / "chunks.json"

STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "what", "how",
    "في", "من", "على", "الى", "إلى", "عن", "ما", "هل", "كيف", "او", "أو", "ال",
}


def tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z0-9_\u0600-\u06FF]+", text.lower())
    out = set()
    for t in tokens:
        if len(t) <= 1 or t in STOPWORDS:
            continue
        if t.startswith("ال") and len(t) > 3:
            out.add(t[2:])
        out.add(t)
    return out


def search_docs(query: str, top_k: int = 4) -> list[dict]:
    if not INDEX_PATH.exists():
        return []
    raw = INDEX_PATH.read_text(encoding="utf-8", errors="ignore").strip()
    if not raw:
        return []
    try:
        chunks = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if not isinstance(chunks, list):
        return []

    q_tokens = tokenize(query)
    q_lower = query.strip().lower()
    if not q_tokens and not q_lower:
        return []

    scored = []
    for item in chunks:
        text = str(item.get("text", "")).strip()
        if not text:
            continue
        c_tokens = tokenize(text)
        overlap = len(q_tokens & c_tokens)
        exact_bonus = 5 if (len(q_lower) >= 2 and q_lower in text.lower()) else 0
        # Penalize TOC-like chunks with heavy dots
        toc_penalty = 3 if (text.count(".") + text.count("…")) > 8 else 0
        score = overlap + exact_bonus - toc_penalty
        if score > 0:
            scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    for score, item in scored[:top_k]:
        results.append({
            "source": item.get("source"),
            "page": item.get("page"),
            "score": score,
            "text": str(item.get("text", ""))[:650],
        })
    return results