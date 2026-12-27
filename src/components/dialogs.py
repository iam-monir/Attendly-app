import io
import time

import segno
import streamlit as st
from PIL import Image

from src.database import db
from src.services import state


@st.dialog("Add photos")
def add_photos_dialog():
    st.write("Take a photo of the room or upload existing ones.")
    mode = st.segmented_control("Source", ["Camera", "Upload"], default="Camera", key="photo_src", label_visibility="collapsed")
    if mode == "Upload":
        files = st.file_uploader("Choose image files", type=["jpg", "jpeg", "png"], accept_multiple_files=True, key="photo_files")
        if files:
            st.session_state.att_images += [Image.open(f) for f in files]
            st.rerun()
    else:
        shot = st.camera_input("Take snapshot", key="photo_cam")
        if shot:
            st.session_state.att_images.append(Image.open(shot))
            st.rerun()
    if st.button("Done", type="primary", width="stretch"):
        st.rerun()


@st.dialog("Create a new class")
def create_class_dialog(teacher_id):
    t = state.terms()
    st.write(f"Add a {t['cls'].lower()} you will take attendance for.")
    code = st.text_input(f"{t['cls']} code", placeholder="CS101")
    name = st.text_input(f"{t['cls']} name", placeholder="Introduction to Programming")
    group = st.text_input(t["group"], placeholder="A")
    dept = st.text_input("Department", placeholder="Computer Science")
    if st.button(f"Create {t['cls'].lower()}", type="primary", width="stretch"):
        if not (code.strip() and name.strip()):
            st.warning("Code and name are required.")
            return
        try:
            db.create_subject(state.inst()["institution_id"], code, name, group, dept, teacher_id)
            st.toast(f"{t['cls']} created")
            st.rerun()
        except Exception:
            st.error("Could not create it. The code may already exist in your institution.")


@st.dialog("Share class link")
def share_class_dialog(name, code):
    app_url = st.secrets.get("APP_URL", "https://your-app-name.streamlit.app").rstrip("/")
    join_url = f"{app_url}/?join-code={code}"
    out = io.BytesIO()
    segno.make(join_url).save(out, kind="png", scale=10, border=1)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**{name}**")
        st.caption("Join link")
        st.code(join_url, language="text")
        st.caption("Join code")
        st.code(code, language="text")
    with c2:
        st.image(out.getvalue(), caption="Scan to join")


def _enroll(student_id, subject):
    if db.is_enrolled(student_id, subject["subject_id"]):
        return "already"
    db.enroll_student(student_id, subject["subject_id"])
    return "ok"


@st.dialog("Join a class")
def join_class_dialog(prefill=""):
    t = state.terms()
    code = st.text_input(f"{t['cls']} code", value=prefill, placeholder="CS101")
    if st.button("Join now", type="primary", width="stretch"):
        sub = db.get_subject_by_code(state.inst()["institution_id"], code) if code.strip() else None
        if not sub:
            st.error(f"No {t['cls'].lower()} found with that code in your institution.")
            return
        result = _enroll(state.user()["id"], sub)
        if result == "already":
            st.info("You are already in this class.")
        else:
            st.success(f"Joined {sub['name']}.")
            time.sleep(1)
            st.query_params.clear()
            st.session_state.pop("pending_join", None)
            st.rerun()
