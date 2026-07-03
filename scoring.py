from config import (
    SECTION_ORDER, QUESTIONS_PER_SECTION, OPTION_MARKS,
    MARKS_PER_SECTION, TOTAL_MARKS, get_grade, get_question_text
)


def score_submission(form):
    """
    form: werkzeug form dict from the submitted HTML form.
    Field naming convention: q_<SECTION>_<QINDEX>  -> value = "1"/"2"/"3"/"4" (option chosen)

    Returns a structured dict:
    {
        "sections": {
            "A": {
                "title": ...,
                "questions": [ {"text":..., "chosen_option":1, "marks":4}, ... ],
                "total": 18
            }, ...
        },
        "grand_total": 84,
        "percentage": 84.0,
        "grade": "A (Excellent)"
    }
    """
    result = {"sections": {}, "grand_total": 0}

    for sec in SECTION_ORDER:
        sec_questions = []
        sec_total = 0
        for qi in range(QUESTIONS_PER_SECTION):
            field = f"q_{sec}_{qi}"
            raw = form.get(field)
            if raw is None:
                raise ValueError(f"Missing answer for Section {sec}, Question {qi+1}")
            chosen = int(raw)  # 1..4
            marks = OPTION_MARKS[chosen - 1]
            sec_total += marks
            sec_questions.append({
                "text": get_question_text(sec, qi),
                "chosen_option": chosen,
                "marks": marks,
            })

        from config import SECTIONS
        result["sections"][sec] = {
            "title": SECTIONS[sec]["title"],
            "questions": sec_questions,
            "total": sec_total,
        }
        result["grand_total"] += sec_total

    result["percentage"] = round(result["grand_total"] / TOTAL_MARKS * 100, 2)
    result["grade"] = get_grade(result["percentage"])
    result["max_total"] = TOTAL_MARKS
    result["max_per_section"] = MARKS_PER_SECTION
    return result
