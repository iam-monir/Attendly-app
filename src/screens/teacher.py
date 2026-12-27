from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st

from src.components.dialogs import add_photos_dialog, create_class_dialog, share_class_dialog
from src.database import db
from src.pipelines.face_pipeline import annotate, scan_photo
from src.pipelines.voice_pipeline import process_bulk_audio
from src.screens import reports
from src.services import state, stats
from src.ui.kit import bar, card, empty, esc, footer, list_card, page_title, pill, show, stats_row


def _greeting():
    return "Good morning" if datetime.now().hour < 12 else "Good afternoon" if datetime.now().hour < 18 else "Good evening"


def _class_cards(subjects, df, key):
    t, minimum = state.terms(), state.minimum()
    if not subjects:
        empty(f"No {t['cls_p'].lower()} yet", f"Create your first {t['cls'].lower()} to start taking attendance.")
        return
    cols = st.columns(3)
    for i, s in enumerate(subjects):
        part = df[df["subject_id"] == s["subject_id"]]
        avg = stats.overall(part)
        last = part["ts"].max()
        last_txt = last.strftime("%d %b, %H:%M") if pd.notna(last) else "No sessions yet"
        with cols[i % 3], card(f"{key}_{s['subject_id']}"):
            show(f'<div style="display:flex;justify-content:space-between">{pill(s["subject_code"])}'
                 f'<span class="at-muted">{esc(t["group"])} {esc(s["section"])}</span></div>'
                 f'<h3 style="margin:10px 0">{esc(s["name"])}</h3>'
                 f'<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:6px"><span class="at-muted">{s["total_students"]} students</span>'
                 f'<b>{avg}% attendance</b></div>{bar(avg, avg < minimum)}'
                 f'<div class="at-muted" style="margin:10px 0 4px">Last class: {last_txt}</div>')
            if st.button("Take attendance", key=f"{key}_take_{s['subject_id']}", icon=":material/photo_camera:", width="stretch"):
                st.session_state.att_subject_id = s["subject_id"]
                st.session_state.page = "attendance"
                st.rerun()
            if st.button("Share join link", key=f"{key}_share_{s['subject_id']}", type="tertiary", icon=":material/share:", width="stretch"):
                share_class_dialog(s["name"], s["subject_code"])


def overview():
    u, t = state.user(), state.terms()
    subjects = db.get_teacher_subjects(u["id"])
    df = stats.to_df(db.get_logs(teacher_id=u["id"]))
    c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
    with c1:
        page_title(_greeting(), f"Your {t['cls_p'].lower()}")
    with c2:
        if st.button(f"New {t['cls'].lower()}", icon=":material/add:", type="primary", width="stretch"):
            create_class_dialog(u["id"])
    week = df[df["ts"] >= pd.Timestamp.now() - pd.Timedelta(days=7)] if len(df) else df
    sess = stats.sessions(df)
    stats_row([(t["cls_p"], len(subjects), "Active this term"), ("Students", sum(s["total_students"] for s in subjects), "Enrolled in total"),
               ("Sessions this week", len(stats.sessions(week)), "Classes recorded"), ("Average attendance", f"{stats.overall(df)}%", "Across all classes")])
    _class_cards(subjects[:3], df, "ov")
    names = {s["subject_id"]: s["name"] for s in subjects}
    rows = [(pill(r.code), f'<b>{esc(names.get(r.subject_id, r._4))}</b><div class="at-muted">{r.ts:%d %b %Y, %H:%M}</div>',
             f'<span>{int(r.present)} of {int(r.total)} present</span>') for r in sess.head(5).itertuples()]
    list_card("Recent sessions", rows)
    footer()


def classes():
    u, t = state.user(), state.terms()
    c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
    with c1:
        page_title("Manage", t["cls_p"])
    with c2:
        if st.button(f"New {t['cls'].lower()}", icon=":material/add:", type="primary", width="stretch", key="new_cls"):
            create_class_dialog(u["id"])
    subjects = db.get_teacher_subjects(u["id"])
    _class_cards(subjects, stats.to_df(db.get_logs(teacher_id=u["id"])), "cl")
    footer()


# ---------- take attendance ----------
def _rows_from_ids(enrolled, present_ids, source):
    return pd.DataFrame([{"student_id": s["student_id"], "Present": s["student_id"] in present_ids,
                          "Roll": s.get("roll_no") or "", "Name": s["name"],
                          "Source": source.get(s["student_id"], "-")} for s in enrolled])


def _scan_photos(enrolled, iid):
    labels = {s["student_id"]: s["name"] for s in enrolled}
    present, source, annotated, unknown = set(), {}, [], 0
    for n, img in enumerate(st.session_state.att_images, 1):
        results = scan_photo(np.array(img.convert("RGB")), iid)
        annotated.append(annotate(img, results, labels))
        for r in results:
            if r["student_id"] in labels:
                present.add(r["student_id"])
                source[r["student_id"]] = f"Photo {n}"
            else:
                unknown += 1
    return present, source, annotated, unknown


def attendance():
    u, t, m = state.user(), state.terms(), state.methods()
    subjects = db.get_teacher_subjects(u["id"])
    if not subjects:
        page_title("Take attendance", "No classes yet")
        empty(f"Create a {t['cls'].lower()} first", "Attendance is recorded for an existing class.")
        if st.button(f"Create a {t['cls'].lower()}", type="primary"):
            create_class_dialog(u["id"])
        return
    options = {f"{s['subject_code']} · {s['name']}": s for s in subjects}
    ids = [s["subject_id"] for s in options.values()]
    start = ids.index(st.session_state.get("att_subject_id")) if st.session_state.get("att_subject_id") in ids else 0
    page_title(state.inst().get("name", ""), "Take attendance")
    c1, c2 = st.columns([2, 1.4], vertical_alignment="bottom")
    with c1:
        label = st.selectbox(t["cls"], list(options), index=start)
    sub = options[label]
    st.session_state.att_subject_id = sub["subject_id"]
    labels = [name for key, name in (("face", "Photo scan"), ("voice", "Voice roll call"), ("manual", "Manual")) if m[key]]
    with c2:
        method = st.segmented_control("Method", labels, default=labels[0], key="att_method", label_visibility="collapsed") or labels[0]
    st.caption(f"{sub['subject_code']} · {sub['name']} · {t['group']} {sub['section']}")
    enrolled = db.get_subject_students(sub["subject_id"])
    if not enrolled:
        empty("No students enrolled", f"Share the join link so students can join this {t['cls'].lower()}.")
        return
    st.session_state.setdefault("att_images", [])
    if st.session_state.get("att_key") != (sub["subject_id"], method):
        st.session_state.att_key, st.session_state.att = (sub["subject_id"], method), None
    left, right = st.columns([1.7, 1], gap="large")
    with left, card("att_left"):
        st.markdown(f"**{method}**")
        if method == "Photo scan":
            _photo_panel(enrolled)
        elif method == "Voice roll call":
            _voice_panel(enrolled)
        else:
            st.caption("Everyone starts as present. Untick the students who are absent, then save.")
            if st.button("Start manual roll", type="primary"):
                st.session_state.att = {"rows": _rows_from_ids(enrolled, {s["student_id"] for s in enrolled}, {}), "images": [], "unknown": 0}
                st.rerun()
    with right, card("att_right"):
        _result_panel(sub)


def _photo_panel(enrolled):
    imgs = st.session_state.att_images
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("Add photos", icon=":material/add_a_photo:", width="stretch"):
            add_photos_dialog()
    with b2:
        if st.button("Clear", type="secondary", width="stretch", disabled=not imgs):
            st.session_state.att_images, st.session_state.att = [], None
            st.rerun()
    with b3:
        if st.button("Run scan", type="primary", icon=":material/center_focus_strong:", width="stretch", disabled=not imgs):
            with st.spinner("Scanning faces..."):
                present, source, annotated, unknown = _scan_photos(enrolled, state.inst()["institution_id"])
            st.session_state.att = {"rows": _rows_from_ids(enrolled, present, source), "images": annotated, "unknown": unknown}
            st.rerun()
    att = st.session_state.get("att")
    shown = att["images"] if att and att["images"] else imgs
    for i, img in enumerate(shown, 1):
        st.image(img, caption=f"Photo {i}", width="stretch")
    if not shown:
        st.info("Add one or more class photos, then run the scan.")


def _voice_panel(enrolled):
    st.caption("Record the room while each student says 'I am present'.")
    audio = st.audio_input("Record classroom audio")
    if st.button("Analyze audio", type="primary", disabled=audio is None):
        candidates = {s["student_id"]: s["voice_embedding"] for s in enrolled if s.get("voice_embedding")}
        if not candidates:
            st.error("None of the enrolled students has a voice profile.")
            return
        with st.spinner("Matching voices..."):
            found = process_bulk_audio(audio.read(), candidates)
        st.session_state.att = {"rows": _rows_from_ids(enrolled, set(found), {k: f"{v:.2f}" for k, v in found.items()}), "images": [], "unknown": 0}
        st.rerun()


def _result_panel(sub):
    att = st.session_state.get("att")
    if not att:
        show('<div class="at-muted">Result</div><div style="font:800 26px Manrope,sans-serif">Nothing yet</div>'
             '<div class="at-muted">Run a scan or start the roll to see who is present.</div>')
        return
    rows = att["rows"]
    edited = st.data_editor(rows[["Present", "Roll", "Name", "Source"]], hide_index=True, width="stretch",
                            disabled=["Roll", "Name", "Source"], key=f"editor_{sub['subject_id']}_{len(rows)}")
    n_present = int(edited["Present"].sum())
    total = len(edited)
    show(f'<div class="at-muted">Result</div><div style="font:800 28px Manrope,sans-serif">{n_present} of {total} present</div>'
         f'{bar(stats.pct(n_present, total))}'
         + (f'<div class="at-muted" style="margin-top:8px">{att["unknown"]} face(s) not matched to this class</div>' if att["unknown"] else ""))
    st.caption("Tick or untick to correct any miss before saving.")
    if st.button("Save attendance", type="primary", width="stretch", icon=":material/check:"):
        stamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        logs = [{"student_id": int(rows.iloc[i]["student_id"]), "subject_id": sub["subject_id"], "timestamp": stamp,
                 "is_present": bool(edited.iloc[i]["Present"])} for i in range(total)]
        try:
            db.create_attendance(logs)
            st.session_state.att, st.session_state.att_images = None, []
            st.toast(f"Attendance saved: {n_present} of {total} present")
            st.rerun()
        except Exception:
            st.error("Could not save. Please try again.")


def records():
    reports.page(scope="teacher")
