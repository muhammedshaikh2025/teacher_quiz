# Teacher Observation Quiz App

A shareable web form for classroom observation scoring:
Observer/Teacher/School/Date/Time → 5 sections (A–E) × 5 questions × 4 weighted
options (4/3/2/1 marks) → auto-graded thank-you page → downloadable PDF report
with per-question marks and bar/pie charts → every submission saved as one row
in a Google Sheet.

## Folder structure
```
teacher_quiz/
├── app.py              # Flask app (routes: form, submit, download pdf)
├── config.py            <-- EDIT THIS to change questions/sections/grading
├── scoring.py           # turns submitted answers into marks
├── sheets.py             <-- put your Google credentials info here
├── pdf_report.py        # builds the PDF + charts
├── requirements.txt
├── templates/
│   ├── form.html
│   └── thankyou.html
├── static/
│   └── style.css
└── generated_pdfs/      # PDFs are temporarily stored here
```

## 1. Edit your questions (optional)
Open `config.py`. Change section titles, the 5 question texts per section,
or the grading bands. Everything else (the form, scoring, PDF) reads from
this file automatically — you never need to touch the HTML.

## 2. Run it locally (test without Google Sheets first)
```bash
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000 — fill the form, submit, and download the PDF.
Until you configure Google Sheets (step 3), the thank-you page will just
show a note that the sheet isn't configured yet; everything else works.

## 3. Connect Google Sheets (so every submission = one row)
1. Go to https://console.cloud.google.com/ → create a new project.
2. In "APIs & Services" → enable **Google Sheets API** and **Google Drive API**.
3. Go to "Credentials" → **Create Credentials** → **Service Account**.
4. Open the new service account → **Keys** → **Add Key** → **JSON**. This
   downloads a file — rename it to `service_account.json` and put it in the
   same folder as `app.py`.
5. Open that JSON file and copy the `client_email` value
   (looks like `xxxxx@xxxxx.iam.gserviceaccount.com`).
6. Create a new Google Sheet (e.g. "Teacher Observation Responses"). Click
   **Share** and share it with that client_email as an **Editor**.
7. Copy the sheet's URL and open `sheets.py`, paste it into `SHEET_URL`
   (or set it as an environment variable `SHEET_URL` instead — recommended
   for deployment, see below).

Restart the app. Every submission will now append one row with: timestamp,
observer, teacher, school, date, time, each section's total, grand total,
percentage, and grade. The header row is added automatically the first time.

## 4. Deploy it so you can share ONE link with many people
Easiest free option: **Render.com**

1. Push this folder to a GitHub repo.
2. On Render: **New → Web Service** → connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add environment variable `SHEET_URL` = your Google Sheet URL.
6. Under "Secret Files", add `service_account.json` with the contents of
   your downloaded key file, mounted at `service_account.json`.
7. Deploy — Render gives you a public URL like
   `https://your-app.onrender.com`. Share that link with observers.

(PythonAnywhere, Railway, or Fly.io work the same way if you prefer those.)

## 5. Viewing results as supervisor
Just open the Google Sheet — one row appears per submission, in real time,
with section totals, grand total, percentage and grade already computed.
You can sort/filter/pivot in Sheets as usual.

## Notes / things you may want to customize
- Marks per option are set in `config.py` → `OPTION_MARKS = [4, 3, 2, 1]`.
- Grade bands (A+, A, B...) are in `config.py` → `GRADE_BANDS`.
- PDFs are stored in `generated_pdfs/` keyed by a random ID and served via
  `/download_pdf/<id>`. On a long-running deployment you may want a cron
  job to delete old PDFs periodically (they're only needed right after
  submission for the download button).
- The form currently requires every question to be answered before it lets
  the user submit (both in the browser and again on the server).
