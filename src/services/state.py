"""Session helpers: current user, institution and the institution's own wording."""
import streamlit as st

PRESETS = {
    "School": ("Class", "Section", "Term"),
    "College": ("Course", "Batch", "Semester"),
    "University": ("Course", "Section", "Semester"),
    "Polytechnic": ("Subject", "Shift", "Semester"),
    "Madrasa": ("Class", "Section", "Term"),
    "Coaching centre": ("Batch", "Course", "Session"),
    "Training institute": ("Course", "Cohort", "Module"),
    "Custom": ("Class", "Group", "Term"),
}


def user():
    return st.session_state.get("user")


def inst():
    return st.session_state.get("inst") or {}


def plural(word):
    return word + ("es" if word.endswith(("s", "sh", "ch", "x")) else "s")


def terms():
    i = inst()
    c, g, p = i.get("class_term", "Class"), i.get("group_term", "Section"), i.get("period_term", "Term")
    return {"cls": c, "cls_p": plural(c), "group": g, "period": p}


def minimum():
    return int(inst().get("min_attendance", 75))


def methods():
    m = inst().get("methods") or {}
    return {"face": m.get("face", True), "voice": m.get("voice", True), "manual": m.get("manual", True)}


def sign_in(role, row, institution):
    st.session_state.user = {"role": role, "id": row[{"admin": "admin_id", "teacher": "teacher_id", "student": "student_id"}[role]],
                             "name": row["name"], "institution_id": institution["institution_id"]}
    st.session_state.inst = institution
    st.session_state.page = "overview"


def sign_out():
    for k in list(st.session_state.keys()):
        del st.session_state[k]
