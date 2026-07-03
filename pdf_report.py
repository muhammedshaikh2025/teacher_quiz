import os
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)

from config import SECTION_ORDER, OPTION_MARKS

styles = getSampleStyleSheet()
TITLE_STYLE = ParagraphStyle("TitleBig", parent=styles["Title"], fontSize=18)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], spaceBefore=14, spaceAfter=6)
NORMAL = styles["Normal"]


def _bar_chart_for_section(section_key, section_data):
    """Bar chart: marks scored per question (out of 4) for one section."""
    qnums = [f"Q{i+1}" for i in range(len(section_data["questions"]))]
    marks = [q["marks"] for q in section_data["questions"]]
    max_mark = max(OPTION_MARKS)

    fig, ax = plt.subplots(figsize=(5, 2.6))
    bars = ax.bar(qnums, marks, color="#904CB0")
    ax.set_ylim(0, max_mark + 0.5)
    ax.set_ylabel("Marks")
    ax.set_title(f"Section {section_key}: Marks per Question (out of {max_mark})")
    for b, m in zip(bars, marks):
        ax.text(b.get_x() + b.get_width() / 2, m + 0.05, str(m), ha="center", fontsize=9)
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf


def _pie_chart_overall(result):
    """Pie chart: contribution of each section's total to the grand total."""
    labels = [f"Sec {s}" for s in SECTION_ORDER]
    values = [result["sections"][s]["total"] for s in SECTION_ORDER]

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.pie(values, labels=labels, autopct="%1.0f%%", startangle=90,
           colors=["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B2"])
    ax.set_title("Section-wise Contribution to Total Marks")
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf


def _bar_chart_section_totals(result):
    """Bar chart: each section's total out of max_per_section."""
    max_per = result["max_per_section"]
    labels = [f"Section {s}" for s in SECTION_ORDER]
    values = [result["sections"][s]["total"] for s in SECTION_ORDER]

    fig, ax = plt.subplots(figsize=(6, 3))
    bars = ax.bar(labels, values, color="#55A868")
    ax.set_ylim(0, max_per + 2)
    ax.set_ylabel(f"Marks (out of {max_per})")
    ax.set_title("Section-wise Totals")
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.3, str(v), ha="center", fontsize=9)
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf


def generate_pdf(meta: dict, result: dict, output_path: str):
    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
        leftMargin=1.5 * cm, rightMargin=1.5 * cm,
    )
    story = []

    # ---------- Header ----------
    story.append(Paragraph("Teacher Observation Report", TITLE_STYLE))
    story.append(Spacer(1, 10))

    info_table_data = [
        ["Observer Name:", meta.get("observer", ""), "Teacher Name:", meta.get("teacher", "")],
        ["School Name:", meta.get("school", ""), "Date:", meta.get("date", "")],
        ["Time:", meta.get("time", ""), "", ""],
    ]
    info_table = Table(info_table_data, colWidths=[3.2 * cm, 5.3 * cm, 3.2 * cm, 5.3 * cm])
    info_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 14))

    # ---------- Each section ----------
    for sec in SECTION_ORDER:
        sec_data = result["sections"][sec]
        story.append(Paragraph(f"Section {sec}: {sec_data['title']}", H2))

        table_data = [["#", "Question", "Marks Obtained (out of 4) "]]
        for i, q in enumerate(sec_data["questions"], start=1):
            table_data.append([str(i), q["text"], f"{q['marks']} / 4"])

        q_table = Table(table_data, colWidths=[1 * cm, 12 * cm, 4 * cm])
        q_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4C72B0")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ]))
        story.append(q_table)
        story.append(Spacer(1, 6))
        story.append(Paragraph(
            f"<b>Section {sec} Total: {sec_data['total']} / {result['max_per_section']}</b>",
            NORMAL
        ))
        story.append(Spacer(1, 8))

        chart_buf = _bar_chart_for_section(sec, sec_data)
        story.append(Image(chart_buf, width=13 * cm, height=6.5 * cm))
        story.append(Spacer(1, 4))

        if sec != SECTION_ORDER[-1]:
            story.append(PageBreak())

    # ---------- Overall summary ----------
    story.append(PageBreak())
    story.append(Paragraph("Overall Summary", H2))
    story.append(Paragraph(
        f"<b>Grand Total: {result['grand_total']} / {result['max_total']}</b> "
        f"({result['percentage']}%)",
        NORMAL
    ))
    story.append(Paragraph(f"<b>Final Grade: {result['grade']}</b>", NORMAL))
    story.append(Spacer(1, 10))

    section_bar_buf = _bar_chart_section_totals(result)
    story.append(Image(section_bar_buf, width=14 * cm, height=7 * cm))
    story.append(Spacer(1, 10))

    pie_buf = _pie_chart_overall(result)
    story.append(Image(pie_buf, width=11 * cm, height=9 * cm))

    doc.build(story)
    return output_path
