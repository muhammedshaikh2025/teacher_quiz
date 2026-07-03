"""
CSV file storage for submissions.
Every submission is saved as a new row in a CSV file in the data/ folder.
"""

import os
import csv
import datetime
from config import SECTION_ORDER, SECTIONS

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)

CSV_FILE = os.path.join(DATA_DIR, "submissions.csv")

HEADER_ROW = [
    "Timestamp",
    "Observer Name",
    "Teacher Name",
    "School Name",
    "Date",
    "Time",
]
for sec in SECTION_ORDER:
    questions = SECTIONS[sec]["questions"]
    for i, q in enumerate(questions, start=1):
        question_text = q["text"] if isinstance(q, dict) else q
        HEADER_ROW.append(f"S {sec} Q{i}: {question_text}")
    HEADER_ROW.append(f"S {sec} Total (out of 20)")
HEADER_ROW += ["Total (out of 100)", "Percentage (%)", "Grade"]


def _ensure_header_exists():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(HEADER_ROW)
        return

    with open(CSV_FILE, "r", newline="") as f:
        reader = csv.reader(f)
        first_row = next(reader, None)
        if first_row == HEADER_ROW:
            return
        rows = [first_row] if first_row is not None else []
        rows.extend(list(reader))

    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER_ROW)
        writer.writerows(rows)


def save_submission_to_csv(meta: dict, result: dict):
    """
    Save submission to CSV file.
    
    meta: {"observer":..., "teacher":..., "school":..., "date":..., "time":...}
    result: output of scoring.score_submission()
    """
    
    _ensure_header_exists()
    
    row = [
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        meta.get("observer", ""),
        meta.get("teacher", ""),
        meta.get("school", ""),
        meta.get("date", ""),
        meta.get("time", ""),
    ]
    
    for sec in SECTION_ORDER:
        questions = result["sections"][sec]["questions"]
        for q in questions:
            row.append(q["marks"])
        row.append(result["sections"][sec]["total"])
    
    row += [result["grand_total"], result["percentage"], result["grade"]]
    
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(row)


def get_csv_file_path():
    """Return the full path to the CSV file."""
    return CSV_FILE
