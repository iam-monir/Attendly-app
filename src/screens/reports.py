from datetime import date, timedelta

import pandas as pd
import streamlit as st
from fpdf import FPDF

from src.database import db
from src.services import state, stats
from src.ui.kit import empty, footer, page_title, stats_row


def _latin(text):
    return str(text).encode("latin-1", "replace").decode("latin-1")


def build_pdf(title, df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 10, _latin(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=9)
    widths = [190 / len(df.columns)] * len(df.columns)
    pdf.set_fill_color(238, 236, 253)
    for col, w in zip(df.columns, widths):
        pdf.cell(w, 8, _latin(col), border=1, fill=True)
    pdf.ln()
    for row in df.itertuples(index=False):
        for value, w in zip(row, widths):
            pdf.cell(w, 7, _latin(value)[:28], border=1)
        pdf.ln()
    return bytes(pdf.output())


def page(scope):
    """scope: 'institution' (admin) or 'teacher' (own classes only)."""
    u, i, t, minimum = state.user(), state.inst(), state.terms(), state.minimum()
    if scope == "teacher":
        subjects, logs = db.get_teacher_subjects(u["id"]), db.get_logs(teacher_id=u["id"])
    else:
        subjects, logs = db.get_institution_subjects(i["institution_id"]), db.get_logs(institution_id=i["institution_id"])
    df = stats.to_df(logs)
    c1, _ = st.columns([2, 1])
    with c1:
        page_title(i.get("name", ""), "Attendance reports" if scope == "institution" else "Attendance records")
    if df.empty:
        empty("No attendance recorded yet", "Reports appear after the first attendance session is saved.")
        footer()
        return
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        choice = st.selectbox(t["cls"], ["All"] + [f"{s['subject_code']} · {s['name']}" for s in subjects])
    with f2:
        span = st.date_input("Date range", (date.today() - timedelta(days=30), date.today()))
    with f3:
        status = st.selectbox("Status", ["All students", f"Below {minimum}%", "On track"])
    with f4:
        query = st.text_input("Search", placeholder="Name or roll number")
    part = df
    if choice != "All":
        part = part[part["code"] == choice.split(" · ")[0]]
    if isinstance(span, (tuple, list)) and len(span) == 2:
        part = part[(part["ts"].dt.date >= span[0]) & (part["ts"].dt.date <= span[1])]
    summary = stats.per_student(part, by_class=choice == "All")
    if query.strip():
        q = query.strip().lower()
        summary = summary[summary["student"].str.lower().str.contains(q) | summary["roll_no"].str.lower().str.contains(q)]
    if status.startswith("Below"):
        summary = summary[summary["pct"] < minimum]
    elif status == "On track":
        summary = summary[summary["pct"] >= minimum]
    stats_row([("Average attendance", f"{stats.overall(part)}%", "For the selected range"),
               ("Sessions held", len(stats.sessions(part)), "Classes recorded"),
               ("Below minimum", int((stats.per_student(part)["pct"] < minimum).sum()), f"Students under {minimum}% overall")])
    chart = stats.daily(part)
    if len(chart):
        st.markdown("##### Daily attendance")
        st.bar_chart(chart, color="#5B4EF0", height=190)
    out = pd.DataFrame({"Student": summary["student"], "Roll no.": summary["roll_no"],
                        **({"Code": summary["code"]} if "code" in summary else {}),
                        "Attended": summary["attended"].astype(str) + " of " + summary["total"].astype(str),
                        "Attendance": summary["pct"],
                        "Status": summary["pct"].map(lambda p: f"Below {minimum}%" if p < minimum else "On track")}).sort_values("Attendance")
    st.dataframe(out, hide_index=True, width="stretch",
                 column_config={"Attendance": st.column_config.ProgressColumn("Attendance", min_value=0, max_value=100, format="%d%%")})
    e1, e2, _ = st.columns([1, 1, 3])
    with e1:
        st.download_button("Export CSV", out.to_csv(index=False).encode(), "attendance_report.csv", "text/csv", icon=":material/download:", width="stretch")
    with e2:
        st.download_button("Export PDF", build_pdf(f"{i.get('name', '')} attendance report", out), "attendance_report.pdf",
                           "application/pdf", icon=":material/picture_as_pdf:", type="primary", width="stretch")
    footer()
