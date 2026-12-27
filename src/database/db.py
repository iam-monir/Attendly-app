"""All Supabase access lives here. Every query is scoped to an institution."""
import secrets
import string

import bcrypt

from src.database.config import supabase

PAGE = 1000  # Supabase returns at most 1000 rows per request


def _all(build):
    """Run build(start, end) page by page and return every row."""
    rows, start = [], 0
    while True:
        data = build(start, start + PAGE - 1).data
        rows += data
        if len(data) < PAGE:
            return rows
        start += PAGE


# ---------- security ----------
def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
    return bool(hashed) and bcrypt.checkpw(pwd.encode(), hashed.encode())


def new_invite_code():
    return "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))


# ---------- institutions ----------
def create_institution(name, itype, class_term, group_term, period_term, min_attendance, methods):
    data = {"name": name, "type": itype, "class_term": class_term, "group_term": group_term,
            "period_term": period_term, "min_attendance": min_attendance, "methods": methods,
            "invite_code": new_invite_code()}
    return supabase.table("institutions").insert(data).execute().data[0]


def list_institutions():
    return supabase.table("institutions").select("institution_id, name, type").order("name").execute().data


def get_institution(institution_id):
    res = supabase.table("institutions").select("*").eq("institution_id", institution_id).execute()
    return res.data[0] if res.data else None


def update_institution(institution_id, fields):
    return supabase.table("institutions").update(fields).eq("institution_id", institution_id).execute().data


# ---------- accounts (admins / teachers / students) ----------
def username_taken(table, institution_id, username):
    res = (supabase.table(table).select("username").eq("institution_id", institution_id)
           .eq("username", username).execute())
    return len(res.data) > 0


def create_admin(institution_id, username, password, name):
    data = {"institution_id": institution_id, "username": username, "password": hash_pass(password), "name": name}
    return supabase.table("admins").insert(data).execute().data[0]


def create_teacher(institution_id, username, password, name):
    data = {"institution_id": institution_id, "username": username, "password": hash_pass(password), "name": name}
    return supabase.table("teachers").insert(data).execute().data[0]


def create_student(institution_id, name, roll_no, username, password, face_embedding=None, voice_embedding=None):
    data = {"institution_id": institution_id, "name": name, "roll_no": roll_no or None, "username": username,
            "password": hash_pass(password) if password else None,
            "face_embedding": face_embedding, "voice_embedding": voice_embedding}
    return supabase.table("students").insert(data).execute().data[0]


def _login(table, institution_id, username, password):
    res = (supabase.table(table).select("*").eq("institution_id", institution_id)
           .eq("username", username).execute())
    if res.data and check_pass(password, res.data[0].get("password")):
        return res.data[0]
    return None


def admin_login(institution_id, username, password):
    return _login("admins", institution_id, username, password)


def teacher_login(institution_id, username, password):
    return _login("teachers", institution_id, username, password)


def student_login(institution_id, username, password):
    return _login("students", institution_id, username, password)


def list_teachers(institution_id):
    return (supabase.table("teachers").select("teacher_id, name, username")
            .eq("institution_id", institution_id).order("name").execute().data)


def get_students(institution_id):
    return _all(lambda s, e: supabase.table("students").select("*").eq("institution_id", institution_id)
                .order("student_id").range(s, e).execute())


def get_student(student_id):
    res = supabase.table("students").select("*").eq("student_id", student_id).execute()
    return res.data[0] if res.data else None


def update_student(student_id, fields):
    return supabase.table("students").update(fields).eq("student_id", student_id).execute().data


# ---------- classes (table name: subjects) ----------
def create_subject(institution_id, code, name, section, department, teacher_id):
    data = {"institution_id": institution_id, "subject_code": code.strip().upper(), "name": name.strip(),
            "section": section.strip(), "department": department.strip() or "General", "teacher_id": teacher_id}
    return supabase.table("subjects").insert(data).execute().data[0]


def _with_counts(rows):
    for r in rows:
        r["total_students"] = (r.get("subject_students") or [{}])[0].get("count", 0)
        r["teacher_name"] = (r.get("teachers") or {}).get("name", "Unassigned")
    return rows


def get_teacher_subjects(teacher_id):
    res = (supabase.table("subjects").select("*, subject_students(count), teachers(name)")
           .eq("teacher_id", teacher_id).order("subject_code").execute())
    return _with_counts(res.data)


def get_institution_subjects(institution_id):
    res = (supabase.table("subjects").select("*, subject_students(count), teachers(name)")
           .eq("institution_id", institution_id).order("subject_code").execute())
    return _with_counts(res.data)


def get_subject_by_code(institution_id, code):
    res = (supabase.table("subjects").select("*").eq("institution_id", institution_id)
           .eq("subject_code", code.strip().upper()).execute())
    return res.data[0] if res.data else None


def get_subject_students(subject_id):
    res = supabase.table("subject_students").select("students(*)").eq("subject_id", subject_id).execute()
    return [r["students"] for r in res.data if r.get("students")]


def enroll_student(student_id, subject_id):
    return supabase.table("subject_students").insert({"student_id": student_id, "subject_id": subject_id}).execute().data


def unenroll_student(student_id, subject_id):
    return (supabase.table("subject_students").delete().eq("student_id", student_id)
            .eq("subject_id", subject_id).execute().data)


def is_enrolled(student_id, subject_id):
    res = (supabase.table("subject_students").select("student_id").eq("student_id", student_id)
           .eq("subject_id", subject_id).execute())
    return len(res.data) > 0


def get_student_subjects(student_id):
    res = supabase.table("subject_students").select("subjects(*, teachers(name))").eq("student_id", student_id).execute()
    return [r["subjects"] for r in res.data if r.get("subjects")]


# ---------- attendance ----------
def create_attendance(logs):
    return supabase.table("attendance_logs").insert(logs).execute().data


_LOG_SELECT = ("*, subjects!inner(subject_id, subject_code, name, section, department, teacher_id, institution_id), "
               "students(name, roll_no)")


def get_logs(institution_id=None, teacher_id=None, student_id=None):
    """Attendance rows with class and student details, filtered by institution, teacher or student."""
    def build(s, e):
        q = supabase.table("attendance_logs").select(_LOG_SELECT)
        if institution_id:
            q = q.eq("subjects.institution_id", institution_id)
        if teacher_id:
            q = q.eq("subjects.teacher_id", teacher_id)
        if student_id:
            q = q.eq("student_id", student_id)
        return q.order("log_id").range(s, e).execute()
    return _all(build)
