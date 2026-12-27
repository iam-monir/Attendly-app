import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

from src.components.dialogs import join_class_dialog
from src.database import db
from src.pipelines.face_pipeline import get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.services import state, stats
from src.ui.kit import card, empty, esc, footer, list_card, page_title, pill, ring, show


def _per_class(subjects, df):
    out = []
    for s in subjects:
        part = df[df["subject_id"] == s["subject_id"]]
        out.append((s, int(part["present"].sum()), len(part)))
    return out


def overview():
    u, t, minimum = state.user(), state.terms(), state.minimum()
    subjects = db.get_student_subjects(u["id"])
    df = stats.to_df(db.get_logs(student_id=u["id"]))
    c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
    with c1:
        page_title("Welcome back", f"Hi, {u['name'].split()[0]}")
    with c2:
        if st.button(f"Join a {t['cls'].lower()}", icon=":material/add:", type="primary", width="stretch"):
            join_class_dialog()
    rows = _per_class(subjects, df)
    attended, total = int(df["present"].sum()), len(df)
    p = stats.pct(attended, total)
    low = [(s, a, b) for s, a, b in rows if b and stats.pct(a, b) < minimum]
    if total == 0:
        msg = "No classes have been recorded for you yet."
    elif low:
        s, a, b = min(low, key=lambda x: stats.pct(x[1], x[2]))
        msg = f"{s['name']} is below {minimum}%. Attend the next {stats.classes_to_recover(a, b, minimum)} classes to get back on track."
    else:
        msg = f"You are above the {minimum}% minimum in every {t['cls'].lower()}."
    show(f'<div class="at-card" style="display:flex;align-items:center;gap:32px;padding:26px 30px;margin-bottom:18px">{ring(p, 150, total > 0 and p < minimum)}'
         f'<div><div class="at-eyebrow">Overall attendance</div><h2 style="margin:6px 0">You attended {attended} of {total} classes</h2>'
         f'<div class="at-muted" style="font-size:15px;max-width:34rem">{esc(msg)}</div></div></div>')
    _cards(rows, minimum, "ov")
    names = {s["subject_id"]: s["name"] for s in subjects}
    recent = df.sort_values("ts", ascending=False).head(5)
    list_card("Recent classes", [(f'<span class="at-av">{esc(r.code[:2])}</span>', f'<b>{esc(names.get(r.subject_id, r._6))}</b><div class="at-muted">{r.ts:%d %b, %H:%M}</div>',
                                  pill("Present", "ok") if r.present else pill("Absent", "no")) for r in recent.itertuples()])
    footer()


def _cards(rows, minimum, key, unenroll=False):
    t = state.terms()
    if not rows:
        empty(f"You have not joined a {t['cls'].lower()}", "Enter the code from your teacher to join one.")
        return
    cols = st.columns(3)
    for i, (s, a, b) in enumerate(rows):
        p = stats.pct(a, b)
        warn = b > 0 and p < minimum
        with cols[i % 3], card(f"{key}_{s['subject_id']}"):
            show(f'<div style="display:flex;justify-content:space-between">{pill(s["subject_code"])}{pill(f"Below {minimum}%", "wr") if warn else pill("On track", "ok")}</div>'
                 f'<div style="display:flex;align-items:center;gap:16px;margin-top:14px">{ring(p, 84, warn)}'
                 f'<div><h3 style="margin:0;font-size:17px">{esc(s["name"])}</h3><div class="at-muted">{a} of {b} classes attended</div></div></div>')
            if unenroll and st.button("Leave", key=f"{key}_leave_{s['subject_id']}", type="tertiary", icon=":material/logout:"):
                db.unenroll_student(state.user()["id"], s["subject_id"])
                st.rerun()


def classes():
    u, t = state.user(), state.terms()
    c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
    with c1:
        page_title("Enrolled", f"My {t['cls_p'].lower()}")
    with c2:
        if st.button(f"Join a {t['cls'].lower()}", icon=":material/add:", type="primary", width="stretch", key="join2"):
            join_class_dialog()
    df = stats.to_df(db.get_logs(student_id=u["id"]))
    _cards(_per_class(db.get_student_subjects(u["id"]), df), state.minimum(), "cl", unenroll=True)
    footer()


def history():
    page_title("Every recorded class", "Attendance history")
    df = stats.to_df(db.get_logs(student_id=state.user()["id"]))
    if df.empty:
        empty("Nothing recorded yet", "Your attendance will appear here after your first class.")
    else:
        out = df.sort_values("ts", ascending=False).assign(Date=lambda d: d["ts"].dt.strftime("%d %b %Y, %H:%M"),
                                                          Status=lambda d: d["present"].map({True: "Present", False: "Absent"}))
        st.dataframe(out[["Date", "code", "class", "Status"]].rename(columns={"code": "Code", "class": "Class"}), hide_index=True, width="stretch")
    footer()


def profile():
    u = state.user()
    page_title("Keep it current", "Face profile")
    st.caption("Update your face photo if you look different, or add a voice sample for voice roll calls.")
    with card("profile"):
        photo = st.camera_input("New face photo")
        audio = st.audio_input("New voice sample (optional)")
        if st.button("Save profile", type="primary", disabled=not (photo or audio)):
            fields = {}
            if photo:
                faces = get_face_embeddings(np.array(Image.open(photo).convert("RGB")))
                if len(faces) != 1:
                    st.error("Exactly one clear face is needed.")
                    return
                fields["face_embedding"] = faces[0].tolist()
            if audio:
                voice = get_voice_embedding(audio.read())
                if voice:
                    fields["voice_embedding"] = voice
            if fields:
                db.update_student(u["id"], fields)
                train_classifier(state.inst()["institution_id"])
                st.success("Profile updated.")
    footer()
