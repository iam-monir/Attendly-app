"""Turns raw attendance rows into the numbers shown on the dashboards."""
import math

import pandas as pd

COLS = ["student_id", "subject_id", "ts", "present", "code", "class", "group", "department", "student", "roll_no"]


def to_df(rows):
    recs = []
    for r in rows:
        sub, stu = r.get("subjects") or {}, r.get("students") or {}
        recs.append({"student_id": r["student_id"], "subject_id": r["subject_id"], "ts": r["timestamp"],
                     "present": bool(r.get("is_present")), "code": sub.get("subject_code", ""),
                     "class": sub.get("name", ""), "group": sub.get("section", ""),
                     "department": sub.get("department") or "General",
                     "student": stu.get("name", ""), "roll_no": stu.get("roll_no") or ""})
    df = pd.DataFrame(recs, columns=COLS)
    df["ts"] = pd.to_datetime(df["ts"].astype(str).str.split(".").str[0], errors="coerce")
    return df


def pct(attended, total):
    return int(round(100 * attended / total)) if total else 0


def overall(df):
    return pct(int(df["present"].sum()), len(df)) if len(df) else 0


def sessions(df):
    """One row per class session (subject + timestamp) with present/total counts."""
    if df.empty:
        return pd.DataFrame(columns=["subject_id", "ts", "code", "class", "present", "total"])
    g = df.groupby(["subject_id", "ts", "code", "class"], as_index=False).agg(present=("present", "sum"), total=("present", "count"))
    return g.sort_values("ts", ascending=False)


def per_student(df, by_class=False):
    if df.empty:
        return pd.DataFrame(columns=["student_id", "student", "roll_no", "code", "attended", "total", "pct"])
    keys = ["student_id", "student", "roll_no"] + (["subject_id", "code"] if by_class else [])
    g = df.groupby(keys, as_index=False).agg(attended=("present", "sum"), total=("present", "count"))
    g["attended"] = g["attended"].astype(int)
    g["pct"] = (100 * g["attended"] / g["total"]).round().astype(int)
    return g


def by_department(df):
    if df.empty:
        return []
    g = df.groupby("department")["present"].agg(["sum", "count"])
    return sorted(((d, pct(int(r["sum"]), int(r["count"]))) for d, r in g.iterrows()), key=lambda x: -x[1])


def daily(df, days=14):
    if df.empty:
        return pd.DataFrame({"Attendance %": []})
    d = df.assign(day=df["ts"].dt.date).groupby("day")["present"].mean().mul(100).round().tail(days)
    d.index = [x.strftime("%d %b") for x in d.index]  # text labels give normal-width bars
    return pd.DataFrame({"Attendance %": d})


def classes_to_recover(attended, total, minimum):
    """How many consecutive classes must be attended to reach the minimum percentage."""
    if total == 0 or 100 * attended >= minimum * total or minimum >= 100:
        return 0
    return math.ceil((minimum * total - 100 * attended) / (100 - minimum))
