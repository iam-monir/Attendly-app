import streamlit as st

from src.components.dialogs import join_class_dialog
from src.screens import admin, auth, setup, student, teacher
from src.services import state
from src.ui.brand import BRAND_NAME
from src.ui.shell import sidebar
from src.ui.theme import inject_css

PAGES = {
    "admin": {"overview": admin.overview, "classes": admin.classes, "teachers": admin.teachers, "students": admin.students,
              "reports": admin.reports_page, "settings": admin.settings},
    "teacher": {"overview": teacher.overview, "classes": teacher.classes, "attendance": teacher.attendance, "reports": teacher.records},
    "student": {"overview": student.overview, "classes": student.classes, "history": student.history, "profile": student.profile},
}


def main():
    st.set_page_config(page_title=f"{BRAND_NAME} · Attendance", page_icon="🐦‍🔥", layout="wide")
    inject_css()
    if (code := st.query_params.get("join-code")):
        st.session_state["pending_join"] = code
    user = state.user()
    if not user:
        st.markdown("<style>[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl']{display:none}</style>", unsafe_allow_html=True)
        {"signin": auth.sign_in_screen, "register": auth.register_screen, "setup": setup.setup_screen}[st.session_state.get("auth_view", "signin")]()
        return
    sidebar()
    pages = PAGES[user["role"]]
    pages.get(st.session_state.get("page"), pages["overview"])()
    if user["role"] == "student" and st.session_state.get("pending_join"):
        join_class_dialog(st.session_state.pop("pending_join"))


main()
