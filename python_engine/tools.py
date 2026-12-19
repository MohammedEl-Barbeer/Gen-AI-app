import json
from analytics import check_pass_status, get_student_summary
from docs_rag import search_docs

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "search_university_docs",
            "description": "Search indexed faculty regulations and PDF documents.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_student_summary",
            "description": "Look up fictional student marks, average, grade, and pass status from CSV.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_pass_status",
            "description": "Check pass status and grade for a given average score.",
            "parameters": {
                "type": "object",
                "properties": {"average": {"type": "number"}},
                "required": ["average"],
            },
        },
    },
]


def execute_tool(name: str, args: dict) -> str:
    if name == "search_university_docs":
        return json.dumps(search_docs(str(args.get("query", "")), top_k=3), ensure_ascii=False)
    if name == "get_student_summary":
        return json.dumps(get_student_summary(str(args.get("query", ""))), ensure_ascii=False)
    if name == "check_pass_status":
        return json.dumps(check_pass_status(float(args.get("average", 0))), ensure_ascii=False)
    return json.dumps({"error": "Unknown tool"})