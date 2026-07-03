"""
CSV file storage for submissions.
Every submission is saved as a new row in a CSV file in the data/ folder.
"""

import os
import csv
import datetime
from config import SECTION_ORDER

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)

CSV_FILE = os.path.join(DATA_DIR, "submissions.csv")

HEADER_ROW = (
    ["Timestamp", "Observer Name", "Teacher Name", "School Name", "Date", "Time"]
    + [f"Section {s} Total" for s in SECTION_ORDER]
    + ["Grand Total", "Percentage (%)", "Grade"]
)


def save_submission_to_csv(meta: dict, result: dict):
    """
    Save submission to CSV file.
    
    meta: {"observer":..., "teacher":..., "school":..., "date":..., "time":...}
    result: output of scoring.score_submission()
    """
    
    # Create CSV file with header if it doesn't exist
    file_exists = os.path.exists(CSV_FILE)
    
    row = [
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        meta.get("observer", ""),
        meta.get("teacher", ""),
        meta.get("school", ""),
        meta.get("date", ""),
        meta.get("time", ""),
    ]
    
    for sec in SECTION_ORDER:
        row.append(result["sections"][sec]["total"])
    
    row += [result["grand_total"], result["percentage"], result["grade"]]
    
    # Write to CSV
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        
        # Write header if file is new
        if not file_exists:
            writer.writerow(HEADER_ROW)
        
        # Write the data row
        writer.writerow(row)


def get_csv_file_path():
    """Return the full path to the CSV file."""
    return CSV_FILE
