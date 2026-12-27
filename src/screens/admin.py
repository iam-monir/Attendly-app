import pandas as pd
import streamlit as st

from src.database import db
from src.screens import reports
from src.services import state, stats
from src.ui.kit import bar, card, empty, esc, footer, list_card, page_title, pill, show, stats_row


def overview():
    i, t, minimum = state.inst(), state.terms(), state.minimum()
    iid = i["institution_id"]
    subjects, students, teachers = db.get_institution_subjects(iid), db.get_students(iid), db.list_teachers(iid)
    df = stats.to_df(db.get_logs(institution_id=iid))
    if st.session_state.pop("show_invite", False):
        st.success(f"Institution created. Share this invite code with teachers and students: **{i['invite_code']}**")
    page_title(f"{i['name']} · {i['type']}", "Institution overview")
    per = stats.per_student(df, by_class=True)
    low = per[per["pct"] < minimum].sort_values("pct")
    stats_row([("Overall attendance", f"{stats.overall(df)}%", "Across all " + t["cls_p"].lower()), ("Students", len(students), "Registered"),
               ("Teachers", len(teachers), "Active accounts"), ("Below minimum", len(low), f"Under {minimum}%")])
    a, b = st.columns([1.4, 1], gap="large")
    with a:
        depts = stats.by_department(df)
        rows = "".join(f'<div style="margin-bottom:16px"><div style="display:flex;justify-content:space-between;margin-bottom:6px">'
                       f'<span style="font-weight:500">{esc(d)}</span><b>{p}%</b></div>{bar(p, p < max(minimum + 10, 85))}</div>' for d, p in depts)
        show(f'<div class="at-card"><h3 style="margin:0 0 16px">Attendance by department</h3>{rows or "<div class=at-muted>No data yet.</div>"}</div>')
    with b:
        names = {s["subject_id"]: s["name"] for s in subjects}
        list_card("Needs attention", [(f'<span class="at-av">{esc("".join(w[0] for w in r.student.split()[:2]).upper())}</span>',
                                       f'<b>{esc(r.student)}</b><div class="at-muted">{esc(names.get(r.subject_id, r.code))} · {r.pct}%</div>',
                                       pill(f"Below {minimum}%", "wr")) for r in low.head(5).itertuples()])
    today = df[df["ts"].dt.date == pd.Timestamp.now().date()] if len(df) else df
    done = set(today["subject_id"]) if len(today) else set()
    missing = [s for s in subjects if s["subject_id"] not in done]
    list_card(f"Today's sessions: {len(done)} of {len(subjects)} {t['cls_p'].lower()} recorded",
              [(pill("Not recorded", "no"), f'<b>{esc(s["teacher_name"])}</b><span class="at-muted"> · {esc(s["name"])} · {esc(s["section"])}</span>', "") for s in missing[:6]])
    footer()


def classes():
    t = state.terms()
    page_title("All", t["cls_p"])
    rows = db.get_institution_subjects(state.inst()["institution_id"])
    if not rows:
        empty(f"No {t['cls_p'].lower()} yet", f"Teachers create {t['cls_p'].lower()} from their own dashboards.")
    else:
        st.dataframe(pd.DataFrame([{"Code": r["subject_code"], t["cls"]: r["name"], t["group"]: r["section"], "Department": r["department"],
                                    "Teacher": r["teacher_name"], "Students": r["total_students"]} for r in rows]), hide_index=True, width="stretch")
    footer()


def teachers():
    i = state.inst()
    page_title("People", "Teachers")
    show(f'<div class="at-card" style="margin-bottom:16px"><div class="at-muted">Invite code for teachers and students</div>'
         f'<div style="font:800 30px Manrope,sans-serif;letter-spacing:.12em">{esc(i["invite_code"])}</div></div>')
    rows = db.list_teachers(i["institution_id"])
    if rows:
        st.dataframe(pd.DataFrame(rows)[["name", "username"]].rename(columns={"name": "Name", "username": "Username"}), hide_index=True, width="stretch")
    else:
        empty("No teachers yet", "Share the invite code so teachers can create their accounts.")
    footer()


def students():
    page_title("People", "Students")
    rows = db.get_students(state.inst()["institution_id"])
    if rows:
        st.dataframe(pd.DataFrame([{"Name": r["name"], "Roll no.": r.get("roll_no") or "", "Username": r.get("username") or "",
                                    "Face enrolled": bool(r.get("face_embedding")), "Voice enrolled": bool(r.get("voice_embedding"))} for r in rows]),
                     hide_index=True, width="stretch")
    else:
        empty("No students yet", "Students register with the invite code and a face photo.")
    footer()


def reports_page():
    reports.page(scope="institution")


def settings():
    i = state.inst()
    page_title("Institution", "Settings")
    m = i.get("methods") or {}
    with card("set_a"):
        name = st.text_input("Institution name", i["name"])
        c1, c2, c3 = st.columns(3)
        with c1:
            cls = st.text_input("We take attendance for", i["class_term"])
        with c2:
            grp = st.text_input("Groups are called", i["group_term"])
        with c3:
            per = st.text_input("Terms are called", i["period_term"])
        minimum = st.slider("Minimum attendance (%)", 50, 100, int(i["min_attendance"]))
        st.markdown("**Check-in methods**")
        face = st.checkbox("Face scan from a class photo", m.get("face", True))
        voice = st.checkbox("Voice roll call", m.get("voice", True))
        manual = st.checkbox("Manual entry by teacher", m.get("manual", True))
        if st.button("Save settings", type="primary"):
            if not (name.strip() and cls.strip() and grp.strip() and per.strip()) or not (face or voice or manual):
                st.error("Fill in every name and enable at least one method.")
            else:
                db.update_institution(i["institution_id"], {"name": name.strip(), "class_term": cls.strip(), "group_term": grp.strip(),
                                                            "period_term": per.strip(), "min_attendance": minimum,
                                                            "methods": {"face": face, "voice": voice, "manual": manual}})
                st.session_state.inst = db.get_institution(i["institution_id"])
                st.toast("Settings saved")
                st.rerun()
    with card("set_b"):
        st.markdown(f"**Invite code:** `{i['invite_code']}`")
        if st.button("Generate a new invite code"):
            db.update_institution(i["institution_id"], {"invite_code": db.new_invite_code()})
            st.session_state.inst = db.get_institution(i["institution_id"])
            st.rerun()
    footer()
