import time

import numpy as np
import streamlit as st
from PIL import Image

from src.database import db
from src.pipelines.face_pipeline import get_face_embeddings, predict_login, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.services import state
from src.ui import images
from src.ui.brand import BRAND_NAME, wordmark
from src.ui.kit import footer, show

ROLES = ["Teacher", "Student", "Admin"]
LOGINS = {"Teacher": ("teacher", db.teacher_login), "Student": ("student", db.student_login), "Admin": ("admin", db.admin_login)}


def _panel():
    items = ["Mark a whole room from one photo", "Confirm answers with voice prints", "Students track their own attendance"]
    bullets = "".join(f'<div class="b"><i>✓</i>{b}</div>' for b in items)
    # Your own photos: put profile.jpg and group.jpg in assets/images/ (see src/ui/images.py)
    me = images.photo("profile", "at-me", "Profile photo", focus="50% 25%")
    group = images.photo("group", "at-group", "Group photo", focus="50% 35%")
    photos = f'<div class="at-photos">{me}{group}</div>' if (me or group) else ""
    show(f'<div class="at-panel"><div>{wordmark()}{photos}</div><div><h1>Every class, accounted for.</h1>{bullets}</div>'
         f'<span style="font-size:13px">Attendance for schools, colleges, universities and training centres.</span></div>')


def _pick_institution(key):
    institutions = db.list_institutions()
    if not institutions:
        return None, []
    names = {i["institution_id"]: i["name"] for i in institutions}
    ids = list(names)
    default = ids.index(st.session_state["last_inst"]) if st.session_state.get("last_inst") in ids else 0
    chosen = st.selectbox("Institution", ids, index=default, format_func=names.get, key=key)
    st.session_state["last_inst"] = chosen
    return chosen, institutions


def _finish_login(role, row, institution_id):
    state.sign_in(role, row, db.get_institution(institution_id))
    st.toast(f"Welcome, {row['name']}")
    time.sleep(0.6)
    st.rerun()


def sign_in_screen():
    left, right = st.columns([1, 1], gap="large")
    with left:
        _panel()
    with right:
        st.markdown("## Welcome back")
        st.caption("Sign in to continue to your classes.")
        inst_id, institutions = _pick_institution("signin_inst")
        if not institutions:
            st.info("No institution exists yet. Create the first one to get started.")
            if st.button("Set up your institution", type="primary", width="stretch"):
                st.session_state.auth_view = "setup"
                st.rerun()
            return
        role = st.segmented_control("I am a", ROLES, default="Teacher", key="signin_role") or "Teacher"
        if st.session_state.get("face_mode") and role == "Student":
            _face_signin(inst_id)
        else:
            with st.form("signin_form"):
                username = st.text_input("Username", placeholder="your.username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in", type="primary", width="stretch")
            if submitted:
                key, fn = LOGINS[role]
                row = fn(inst_id, username.strip(), password) if username and password else None
                if row:
                    _finish_login(key, row, inst_id)
                else:
                    st.error("Wrong username or password for this institution and role.")
            st.markdown('<div class="at-muted" style="text-align:center">or</div>', unsafe_allow_html=True)
            if st.button("Sign in with your face", icon=":material/face:", width="stretch", disabled=role != "Student",
                         help="Face sign-in is available for students."):
                st.session_state.face_mode = True
                st.rerun()
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Create an account", width="stretch", type="tertiary"):
                st.session_state.auth_view = "register"
                st.rerun()
        with c2:
            if st.button("Set up a new institution", width="stretch", type="tertiary"):
                st.session_state.auth_view = "setup"
                st.rerun()
    footer()


def _face_signin(inst_id):
    photo = st.camera_input("Look at the camera")
    if photo:
        with st.spinner("Scanning..."):
            student_id, faces = predict_login(np.array(Image.open(photo).convert("RGB")), inst_id)
        if faces == 0:
            st.warning("No face found. Try again with better light.")
        elif faces > 1:
            st.warning("More than one face found. Only you should be in the frame.")
        elif student_id:
            student = db.get_student(student_id)
            st.session_state.pop("face_mode", None)
            _finish_login("student", student, inst_id)
        else:
            st.info("Face not recognised. Create an account to enroll your face.")
    if st.button("Use password instead", type="tertiary"):
        st.session_state.pop("face_mode", None)
        st.rerun()


def _check_invite(inst_id, code):
    inst = db.get_institution(inst_id)
    return bool(inst) and code.strip().upper() == inst["invite_code"]


def register_screen():
    left, right = st.columns([1, 1], gap="large")
    with left:
        _panel()
    with right:
        st.markdown("## Create your account")
        st.caption("Ask your institution's administrator for the invite code.")
        inst_id, institutions = _pick_institution("register_inst")
        if not institutions:
            st.info("No institution exists yet.")
        else:
            role = st.segmented_control("I am a", ["Teacher", "Student"], default="Teacher", key="register_role") or "Teacher"
            code = st.text_input("Invite code", placeholder="6 characters", max_chars=6)
            _teacher_form(inst_id, code) if role == "Teacher" else _student_form(inst_id, code)
        if st.button("Back to sign in", type="tertiary"):
            st.session_state.auth_view = "signin"
            st.rerun()
    footer()


def _teacher_form(inst_id, code):
    name = st.text_input("Full name")
    username = st.text_input("Username")
    pw = st.text_input("Password", type="password")
    pw2 = st.text_input("Confirm password", type="password")
    if st.button("Create teacher account", type="primary", width="stretch"):
        if not (name and username and pw):
            st.error("All fields are required.")
        elif pw != pw2 or len(pw) < 6:
            st.error("Passwords must match and be at least 6 characters.")
        elif not _check_invite(inst_id, code):
            st.error("The invite code is not correct.")
        elif db.username_taken("teachers", inst_id, username.strip()):
            st.error("That username is already taken.")
        else:
            db.create_teacher(inst_id, username.strip(), pw, name.strip())
            st.success("Account created. You can sign in now.")
            time.sleep(1.2)
            st.session_state.auth_view = "signin"
            st.rerun()


def _student_form(inst_id, code):
    photo = st.camera_input("Position your face in the centre")
    name = st.text_input("Full name")
    roll = st.text_input("Roll number (optional)")
    username = st.text_input("Username")
    pw = st.text_input("Password", type="password")
    st.caption("Optional: record a short phrase such as 'I am present' to enable voice attendance.")
    audio = st.audio_input("Voice sample")
    if st.button("Create student account", type="primary", width="stretch"):
        if not (photo and name and username and pw):
            st.error("Photo, name, username and password are required.")
        elif len(pw) < 6:
            st.error("Password must be at least 6 characters.")
        elif not _check_invite(inst_id, code):
            st.error("The invite code is not correct.")
        elif db.username_taken("students", inst_id, username.strip()):
            st.error("That username is already taken.")
        else:
            faces = get_face_embeddings(np.array(Image.open(photo).convert("RGB")))
            if len(faces) != 1:
                st.error("Exactly one clear face is needed in the photo.")
                return
            voice = get_voice_embedding(audio.read()) if audio else None
            row = db.create_student(inst_id, name.strip(), roll.strip(), username.strip(), pw, faces[0].tolist(), voice)
            train_classifier(inst_id)
            _finish_login("student", row, inst_id)
