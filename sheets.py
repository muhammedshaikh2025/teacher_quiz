"""
Google Sheets integration.

SETUP (one-time, do this before running the app):
1. Go to https://console.cloud.google.com/ -> create a project.
2. Enable "Google Sheets API" and "Google Drive API" for that project.
3. Create credentials -> Service Account -> create a key (JSON) -> download it.
4. Rename the downloaded file to  service_account.json  and place it in this
   same folder as app.py.
5. Open the JSON file, copy the "client_email" value (looks like
   xxxx@xxxx.iam.gserviceaccount.com).
6. Create a Google Sheet (e.g. "Teacher Observation Responses"), click Share,
   and share it with that client_email as an Editor.
7. Copy the Sheet's URL and put it in SHEET_URL below (or set env var SHEET_URL).
"""

import os
import datetime
import gspread
from google.oauth2.service_account import Credentials
from config import SECTION_ORDER

SHEET_URL = os.environ.get(
    "SHEET_URL",
    "PUT_YOUR_GOOGLE_SHEET_URL_HERE"
)
CREDS_FILE = os.path.join(os.path.dirname(__file__), "service_account.json")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

HEADER_ROW = (
    ["Timestamp", "Observer Name", "Teacher Name", "School Name", "Date", "Time"]
    + [f"Section {s} Total" for s in SECTION_ORDER]
    + ["Grand Total", "Percentage", "Grade"]
)


def _get_worksheet():
    if not os.path.exists(CREDS_FILE):
        raise FileNotFoundError(
            "service_account.json not found. See setup instructions at the "
            "top of sheets.py"
        )
    creds = Credentials.from_service_account_file(CREDS_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open_by_url(SHEET_URL)
    ws = sheet.sheet1

    # Add header row if the sheet is empty
    if ws.row_count == 0 or not ws.get_all_values():
        ws.append_row(HEADER_ROW)
    elif ws.get_all_values()[0] != HEADER_ROW:
        # sheet has content but no matching header -> insert header at top
        ws.insert_row(HEADER_ROW, 1)

    return ws


def save_submission_to_sheet(meta: dict, result: dict):
    """
    meta: {"observer":..., "teacher":..., "school":..., "date":..., "time":...}
    result: output of scoring.score_submission()
    """
    ws = _get_worksheet()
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

    ws.append_row(row)
