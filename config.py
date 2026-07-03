# ============================================================
# EDIT THIS FILE to change section names, questions, or options.
# Everything else (form, scoring, PDF, charts) reads from here.
# ============================================================

# Marks awarded for choosing option 1 / 2 / 3 / 4 respectively.
# Option 1 = best (4 marks), Option 4 = weakest (1 mark).
OPTION_MARKS = [4, 3, 2, 1]

# Default answer-choice labels (used unless a question overrides them)
DEFAULT_OPTIONS = ["Excellent", "Good", "Average", "Needs Improvement"]

# ------------------------------------------------------------
# SECTIONS: each has a name/title and 5 questions.
# You can change 'options' per question if needed, otherwise
# DEFAULT_OPTIONS is used.
# ------------------------------------------------------------
SECTIONS = {
    "A": {
        "title": "Lesson Planning & Preparation",
        "questions": [
            "Was the lesson plan well structured and organized?",
            "Did the teacher prepare adequate teaching aids/materials?",
            "Were the learning objectives clearly defined?",
            "Was the content aligned with the syllabus/curriculum?",
            "Did the teacher prepare for anticipated student questions?",
        ],
    },
    "B": {
        "title": "Classroom Management",
        "questions": [
            "How well did the teacher manage classroom discipline?",
            "Was classroom time used effectively?",
            "Did the teacher handle disruptions appropriately?",
            "Was the seating/activity arrangement suitable for the lesson?",
            "Did the teacher maintain a positive classroom environment?",
        ],
    },
    "C": {
        "title": "Teaching Methodology",
        "questions": [
            "How was the overall teaching methodology/performance?",
            "Did the teacher use appropriate teaching aids (board, PPT, models)?",
            "Was the pace of teaching suitable for students?",
            "Did the teacher use real-life examples to explain concepts?",
            "Was the language/communication clear and audible?",
        ],
    },
    "D": {
        "title": "Student Engagement",
        "questions": [
            "How actively were students participating in the lesson?",
            "Did the teacher encourage questions and discussion?",
            "Were students given opportunities for hands-on/practical work?",
            "Did the teacher address different learning paces among students?",
            "Was there visible student interest throughout the session?",
        ],
    },
    "E": {
        "title": "Assessment & Feedback",
        "questions": [
            "Did the teacher assess student understanding during the lesson?",
            "Was feedback given to students in a constructive manner?",
            "Did the teacher summarize/recap key points at the end?",
            "Were home assignments/practice tasks given appropriately?",
            "Overall, how effective was the lesson in achieving its objective?",
        ],
    },
}

SECTION_ORDER = ["A", "B", "C", "D", "E"]
QUESTIONS_PER_SECTION = 5
MARKS_PER_SECTION = QUESTIONS_PER_SECTION * max(OPTION_MARKS)   # 20
TOTAL_MARKS = MARKS_PER_SECTION * len(SECTION_ORDER)            # 100

# ------------------------------------------------------------
# GRADE BANDS based on percentage (edit thresholds as you like)
# ------------------------------------------------------------
GRADE_BANDS = [
    (90, "A+ (Outstanding)"),
    (80, "A (Excellent)"),
    (70, "B (Very Good)"),
    (60, "C (Good)"),
    (50, "D (Satisfactory)"),
    (0,  "E (Needs Improvement)"),
]


def get_grade(percentage: float) -> str:
    for threshold, label in GRADE_BANDS:
        if percentage >= threshold:
            return label
    return GRADE_BANDS[-1][1]


def get_options_for(section_key, q_index):
    """Return the 4 option labels for a given question (falls back to defaults)."""
    q = SECTIONS[section_key]["questions"][q_index]
    if isinstance(q, dict):
        return q.get("options", DEFAULT_OPTIONS)
    return DEFAULT_OPTIONS


def get_question_text(section_key, q_index):
    q = SECTIONS[section_key]["questions"][q_index]
    if isinstance(q, dict):
        return q["text"]
    return q


# ============================================================
# CSV Download Protection
# ============================================================
# Set a password that only selected people can use to download all responses.
# Change this to your own password before deploying!
CSV_DOWNLOAD_PASSWORD = "omotec123"
