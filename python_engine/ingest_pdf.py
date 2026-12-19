import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "data" / "docs"
INDEX_PATH = BASE_DIR / "data" / "index" / "chunks.json"

SUPPORTED_EXTS = {".pdf", ".md", ".txt", ".csv", ".docx", ".xlsx"}
AR_CHAR = r"\u0600-\u06FF"


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[.\u066B\u066C·]{3,}", " ", text)
    text = re.sub(r"([\u0621-\u064A])\1{2,}", r"\1", text)
    text = re.sub(rf"(?<![{AR_CHAR}])([{AR_CHAR}])\s+(?=[{AR_CHAR}])", r"\1", text)
    text = re.sub(rf"(?<=[{AR_CHAR}])\s+([{AR_CHAR}])(?![{AR_CHAR}])", r"\1", text)
    text = re.sub(r"\b([A-Z]{2,4})\s+(\d{3})\b", r"\1\2", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def is_toc_noise(text: str) -> bool:
    return (text.count(".") + text.count("…")) > 12 and len(text) < 500


def chunk_text(text: str, size: int = 650, overlap: int = 100) -> list[str]:
    cleaned = clean_text(text)
    if not cleaned:
        return []
    chunks, start = [], 0
    while start < len(cleaned):
        end = min(len(cleaned), start + size)
        part = cleaned[start:end].strip()
        if part and not is_toc_noise(part):
            chunks.append(part)
        if end == len(cleaned):
            break
        start = max(0, end - overlap)
    return chunks


def extract_file_chunks(file_path: Path) -> list[dict]:
    now = datetime.now(timezone.utc).isoformat()
    ext = file_path.suffix.lower()
    records = []

    if ext == ".pdf":
        reader = PdfReader(str(file_path))
        if reader.is_encrypted:
            try:
                if not reader.decrypt(""):
                    return [{"source": file_path.name, "page": 1, "chunk_id": f"{file_path.name}:enc", "text": "Encrypted PDF.", "updated_at": now}]
            except Exception:
                return [{"source": file_path.name, "page": 1, "chunk_id": f"{file_path.name}:enc", "text": "Failed to decrypt PDF.", "updated_at": now}]
        for p_idx, page in enumerate(reader.pages, start=1):
            cleaned = clean_text(page.extract_text() or "")
            for c_idx, part in enumerate(chunk_text(cleaned), start=1):
                records.append({"source": file_path.name, "page": p_idx, "chunk_id": f"{file_path.name}:p{p_idx}:c{c_idx}", "text": part, "updated_at": now})

    elif ext in {".md", ".txt"}:
        raw = file_path.read_text(encoding="utf-8", errors="ignore")
        for c_idx, part in enumerate(chunk_text(raw), start=1):
            records.append({"source": file_path.name, "page": 1, "chunk_id": f"{file_path.name}:p1:c{c_idx}", "text": part, "updated_at": now})

    elif ext == ".csv":
        with file_path.open(encoding="utf-8", errors="ignore", newline="") as f:
            rows = list(csv.reader(f))
        for r_idx, row in enumerate(rows, start=1):
            line = " | ".join(c.strip() for c in row if c and c.strip())
            if line:
                records.append({"source": file_path.name, "page": r_idx, "chunk_id": f"{file_path.name}:r{r_idx}", "text": clean_text(line), "updated_at": now})

    elif ext == ".docx":
        from docx import Document
        doc = Document(str(file_path))
        parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for tbl in doc.tables:
            for row in tbl.rows:
                line = " | ".join(c.text.strip() for c in row.cells if c.text.strip())
                if line:
                    parts.append(line)
        for c_idx, part in enumerate(chunk_text("\n".join(parts)), start=1):
            records.append({"source": file_path.name, "page": 1, "chunk_id": f"{file_path.name}:c{c_idx}", "text": part, "updated_at": now})

    elif ext == ".xlsx":
        from openpyxl import load_workbook
        wb = load_workbook(str(file_path), data_only=True)
        for s_idx, ws in enumerate(wb.worksheets, start=1):
            lines = [f"Sheet: {ws.title}"]
            for row in ws.iter_rows(values_only=True):
                vals = [str(v).strip() for v in row if v is not None and str(v).strip()]
                if vals:
                    lines.append(" | ".join(vals))
            for c_idx, part in enumerate(chunk_text("\n".join(lines)), start=1):
                records.append({"source": file_path.name, "page": s_idx, "chunk_id": f"{file_path.name}:s{s_idx}:c{c_idx}", "text": part, "updated_at": now})

    return records


def rebuild_index() -> dict:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    all_chunks, indexed_files = [], []
    for f in sorted(DOCS_DIR.iterdir()):
        if f.is_file() and f.suffix.lower() in SUPPORTED_EXTS:
            recs = extract_file_chunks(f)
            all_chunks.extend(recs)
            indexed_files.append({"file": f.name, "chunks": len(recs)})
    INDEX_PATH.write_text(json.dumps(all_chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"files_count": len(indexed_files), "chunks_count": len(all_chunks), "files": indexed_files}


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"ok": True, "data": rebuild_index()}, ensure_ascii=False))