import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "data" / "docs"
DATA_DIR = BASE_DIR / "data"


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Markdown guide
    (DOCS_DIR / "faculty_regulations_guide.md").write_text(
        "# دليل اللائحة الداخلية - كلية الحاسبات والمعلومات\n"
        "- الحد الأدنى للنجاح في المقرر: 60% مع تحقيق 30% على الأقل في الامتحان النهائي.\n"
        "- نسبة الحضور المطلوبة لدخول الامتحان النهائي: 75% من المحاضرات والتمارين.\n"
        "- إجمالي الساعات المعتمدة للتخرج: 142 ساعة معتمدة.\n"
        "- الأقسام العلمية الأساسية: علوم الحاسب (CS)، نظم المعلومات (IS)، تكنولوجيا المعلومات (IT).\n",
        encoding="utf-8",
    )

    # 2. TXT summary
    (DOCS_DIR / "graduation_and_gpa_rules.txt").write_text(
        "قواعد الإنذار والمعدل التراكمي (CGPA):\n"
        "يحصل الطالب على إنذار أكاديمي إذا قل المعدل التراكمي عن 2.00 في فصل نظامي.\n"
        "يُسجل مشروع التخرج (GP401) بعد اجتياز 93 ساعة معتمدة.\n"
        "يُسجل التدريب الميداني (TR201) بعد اجتياز 71 ساعة معتمدة.\n",
        encoding="utf-8",
    )

    # 3. CSV courses catalog for RAG
    with (DOCS_DIR / "courses_catalog.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code", "name_ar", "name_en", "credits", "prereq", "department"])
        w.writerow(["CS307", "تفاعل الإنسان مع الحاسب", "Human Computer Interaction", 3, "CS102", "CS"])
        w.writerow(["IS304", "برمجة الويب المتقدمة", "Advanced Web Programming", 3, "IS101", "IS"])
        w.writerow(["IT309", "أمن الحاسبات والشبكات", "Computer and Network Security", 3, "IT201", "IT"])

    # 4. DOCX (requires python-docx)
    try:
        from docx import Document

        doc = Document()
        doc.add_heading("ملخص البرامج النوعية - كلية الحاسبات والمعلومات", level=1)
        doc.add_paragraph("تشمل البرامج النوعية: هندسة البرمجيات، المعلوماتية الطبية، الذكاء الاصطناعي، والشبكات والأمن السيبراني.")
        doc.save(str(DOCS_DIR / "special_programs.docx"))
    except ImportError:
        pass

    # 5. XLSX (requires openpyxl)
    try:
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "Levels"
        ws.append(["Level", "Name", "Min_Credits", "Max_Credits"])
        ws.append([1, "Freshman", 0, 29])
        ws.append([2, "Sophomore", 30, 65])
        ws.append([3, "Junior", 66, 98])
        ws.append([4, "Senior", 99, 142])
        wb.save(str(DOCS_DIR / "study_levels.xlsx"))
    except ImportError:
        pass

    # 6. Fictional students CSV for analytics tool
    with (DATA_DIR / "students_sample.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["student_id", "name", "track", "course_1", "course_2", "course_3", "course_4"])
        w.writerow(["S101", "Omar Hassan", "CS", 88, 91, 85, 90])
        w.writerow(["S102", "Nadia Samir", "IS", 76, 81, 79, 74])
        w.writerow(["S103", "Karim Adel", "AI", 94, 92, 89, 95])
        w.writerow(["S104", "Salma Tarek", "CS", 58, 63, 61, 55])

    print(json.dumps({"ok": True, "docs_dir": str(DOCS_DIR)}, ensure_ascii=False))


if __name__ == "__main__":
    main()