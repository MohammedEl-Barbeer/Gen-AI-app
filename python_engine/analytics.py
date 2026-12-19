import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "students_sample.csv"


def grade_from_avg(avg: float) -> str:
    if avg >= 85:
        return "A"
    if avg >= 75:
        return "B"
    if avg >= 65:
        return "C"
    if avg >= 50:
        return "D"
    return "F"


def check_pass_status(average: float) -> dict:
    avg = float(average)
    passed = avg >= 50.0
    return {
        "average": round(avg, 2),
        "grade": grade_from_avg(avg),
        "passed": passed,
        "status": "Passed" if passed else "Failed / Probation Risk",
    }


def get_student_summary(query: str) -> dict:
    if not CSV_PATH.exists():
        return {"found": False, "error": "students_sample.csv not found"}

    q = query.strip().lower()
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        sid = (row.get("student_id") or "").strip().lower()
        name = (row.get("name") or "").strip().lower()
        if q == sid or (q and q in name):
            scores = [
                float(row.get("course_1", 0) or 0),
                float(row.get("course_2", 0) or 0),
                float(row.get("course_3", 0) or 0),
                float(row.get("course_4", 0) or 0),
            ]
            avg = round(sum(scores) / len(scores), 2)
            status = check_pass_status(avg)
            return {
                "found": True,
                "student_id": row.get("student_id"),
                "name": row.get("name"),
                "track": row.get("track"),
                "scores": scores,
                "average": avg,
                "grade": status["grade"],
                "status": status["status"],
            }

    return {"found": False, "message": "No matching fictional student record found."}