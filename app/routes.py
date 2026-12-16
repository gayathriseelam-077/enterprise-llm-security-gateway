
from fastapi import APIRouter, Form
from fastapi.responses import StreamingResponse
import io
import csv
import ast

from app.database import save_log, get_logs, export_logs
from app.pii_detector import detect_pii, redact_pii
from app.prompt_filter import check_prompt_injection
from app.llm import ask_llm

router = APIRouter()


# ==========================================
# Helper: Read PII Results
# ==========================================

def parse_pii(value):
    if isinstance(value, list):
        return value

    try:
        result = ast.literal_eval(value)
        return result if isinstance(result, list) else []
    except (ValueError, SyntaxError, TypeError):
        return []


def get_pii_type(item):
    if isinstance(item, dict):
        return (
            item.get("entity_type")
            or item.get("entity")
            or item.get("type")
            or "OTHER"
        )

    return str(item)


# ==========================================
# Scan Prompt
# ==========================================

@router.post("/scan")
def scan_prompt(prompt: str = Form(...)):

    pii_result = detect_pii(prompt)
    redacted_prompt = redact_pii(prompt)

    injection_result = check_prompt_injection(prompt)

    is_safe = not bool(injection_result)

    status = {
        "safe": is_safe,
        "reason": (
            "Safe" if is_safe
            else "Prompt Injection Detected"
        )
    }

    # Generate response only for safe prompts
    if is_safe:
        try:
            llm_response = ask_llm(redacted_prompt)
        except Exception as error:
            llm_response = "LLM Error: " + str(error)
    else:
        llm_response = "Blocked: Malicious prompt detected."

    # Save every scan
    save_log(
        prompt,
        pii_result,
        injection_result,
        status
    )

    return {
        "original_prompt": prompt,
        "redacted_prompt": redacted_prompt,
        "pii": pii_result,
        "prompt_injection": injection_result,
        "status": status,
        "llm_response": llm_response
    }


# ==========================================
# Audit Logs
# ==========================================

@router.get("/logs")
def logs():

    rows = get_logs()

    return [
        {
            "id": row[0],
            "prompt": row[1],
            "pii": row[2],
            "injection": row[3],
            "status": row[4],
            "time": row[5]
        }
        for row in rows
    ]


# ==========================================
# Dashboard Statistics
# ==========================================

@router.get("/stats")
def stats():

    rows = get_logs()

    total_requests = len(rows)
    pii_scans = 0
    total_pii_entities = 0
    safe = 0
    blocked = 0
    pii_stats = {}

    for row in rows:

        entities = parse_pii(row[2])

        if entities:
            pii_scans += 1

        for entity in entities:
            entity_type = get_pii_type(entity)
            pii_stats[entity_type] = (
                pii_stats.get(entity_type, 0) + 1
            )
            total_pii_entities += 1

        if row[4] == "SAFE":
            safe += 1
        else:
            blocked += 1

    security_score = (
        round((safe / total_requests) * 100)
        if total_requests else 100
    )

    return {
        "total_requests": total_requests,
        "pii_found": pii_scans,
        "total_pii_entities": total_pii_entities,
        "threats_blocked": blocked,
        "security_score": security_score,
        "pii_stats": pii_stats
    }


# ==========================================
# Chart Data
# ==========================================

@router.get("/chart-data")
def chart_data():

    rows = get_logs()

    safe = sum(1 for row in rows if row[4] == "SAFE")
    blocked = sum(1 for row in rows if row[4] == "BLOCKED")

    pii = sum(1 for row in rows if parse_pii(row[2]))
    no_pii = len(rows) - pii

    return {
        "safe": safe,
        "blocked": blocked,
        "pii": pii,
        "no_pii": no_pii
    }


# ==========================================
# Export Audit Logs
# ==========================================

@router.get("/export")
def export_csv():

    rows = export_logs()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Prompt",
        "PII",
        "Status",
        "Time"
    ])

    writer.writerows(rows)

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=audit_logs.csv"
        }
    )
