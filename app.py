import os
import uuid
from flask import Flask, render_template, request, send_from_directory, abort, session, redirect, url_for

from config import SECTION_ORDER, SECTIONS, get_options_for, CSV_DOWNLOAD_PASSWORD
from scoring import score_submission
from pdf_report import generate_pdf
from csv_storage import save_submission_to_csv

# sheets.py needs a real service_account.json + SHEET_URL to work.
# We import lazily and fail gracefully if it's not configured yet,
# so you can test the form locally before setting up Google Sheets.
try:
    from sheets import save_submission_to_sheet
    SHEETS_AVAILABLE = True
except Exception:
    SHEETS_AVAILABLE = False

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

PDF_DIR = os.path.join(os.path.dirname(__file__), "generated_pdfs")
os.makedirs(PDF_DIR, exist_ok=True)


@app.route("/", methods=["GET"])
def form():
    return render_template(
        "form.html",
        section_order=SECTION_ORDER,
        sections=SECTIONS,
        get_options_for=get_options_for,
    )


@app.route("/submit", methods=["POST"])
def submit():
    meta = {
        "observer": request.form.get("observer_name", "").strip(),
        "teacher": request.form.get("teacher_name", "").strip(),
        "school": request.form.get("school_name", "").strip(),
        "date": request.form.get("obs_date", "").strip(),
        "time": request.form.get("obs_time", "").strip(),
    }

    try:
        result = score_submission(request.form)
    except ValueError as e:
        return f"Form incomplete: {e}. Please go back and answer all questions.", 400

    # Save to CSV file (one row per submission)
    try:
        save_submission_to_csv(meta, result)
        csv_status = "ok"
    except Exception as e:
        csv_status = f"error: {e}"

    # Save to Google Sheet (one row per submission)
    sheet_status = None
    if SHEETS_AVAILABLE:
        try:
            save_submission_to_sheet(meta, result)
            sheet_status = "ok"
        except Exception as e:
            sheet_status = f"error: {e}"
    else:
        sheet_status = "not_configured"

    # Generate the PDF report and store it under a unique id
    report_id = uuid.uuid4().hex
    pdf_path = os.path.join(PDF_DIR, f"{report_id}.pdf")
    generate_pdf(meta, result, pdf_path)

    return render_template(
        "thankyou.html",
        meta=meta,
        result=result,
        report_id=report_id,
        sheet_status=sheet_status,
    )


@app.route("/download_pdf/<report_id>")
def download_pdf(report_id):
    # basic safety: only allow hex uuid filenames
    if not all(c in "0123456789abcdef" for c in report_id) or len(report_id) != 32:
        abort(404)
    filename = f"{report_id}.pdf"
    if not os.path.exists(os.path.join(PDF_DIR, filename)):
        abort(404)
    return send_from_directory(PDF_DIR, filename, as_attachment=True,
                                download_name="Teacher_Observation_Report.pdf")


@app.route("/csv_login", methods=["GET", "POST"])
def csv_login():
    """Login page to access CSV download."""
    if request.method == "POST":
        password = request.form.get("password", "").strip()
        if password == CSV_DOWNLOAD_PASSWORD:
            session["csv_authorized"] = True
            return redirect(url_for("download_csv"))
        else:
            return render_template("csv_login.html", error="Incorrect password")
    return render_template("csv_login.html", error=None)


@app.route("/download_csv")
def download_csv():
    """Download CSV file - only if authorized."""
    if not session.get("csv_authorized"):
        return redirect(url_for("csv_login"))
    
    from csv_storage import get_csv_file_path
    csv_path = get_csv_file_path()
    data_dir = os.path.dirname(csv_path)
    filename = os.path.basename(csv_path)
    if not os.path.exists(csv_path):
        abort(404)
    return send_from_directory(data_dir, filename, as_attachment=True,
                                download_name="Teacher_Observations.csv")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)  # keep this False in production
