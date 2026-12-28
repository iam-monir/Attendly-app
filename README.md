<div align="center">

# Attendance that takes itself.

**Take a class photo or record voices, check the result, and save.**

[**🚀 Open Attendly**](https://attendly-app.streamlit.app)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-database-3FCF8E?logo=supabase&logoColor=white)

<img src="docs/screenshots/present.png" alt="present dashboard" width="900">

<br><sub>Attendance via student face detection</sub>
</div>


<img src="docs/screenshots/teacher.png" alt="Teacher dashboard" width="900">

</div>

| 📸 By photo | 🎙️ By voice | ✍️ By hand |
|:---:|:---:|:---:|
| Match faces in a class picture | Match students' voice samples | Mark or correct before saving |

<div align="center">
<img src="docs/screenshots/student.png" alt="Student attendance overview" width="750">
<br><sub>Students can follow their own attendance. Screenshots show test data.</sub>
</div>

---

# Attendly – attendance for every institution (Streamlit)

Face, voice and manual attendance for schools, colleges, universities, polytechnics, madrasas, coaching centres and training institutes.
Three roles: **Admin** (institution overview, reports, settings), **Teacher** (classes, take attendance, records) and **Student** (own attendance, join classes, face profile).

## Run locally
Python **3.12** and Git are required.
```bash
python3.12 -m venv .venv && source .venv/bin/activate      # Windows: py -3.12 -m venv .venv ; .venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then fill in your values
streamlit run app.py
```

## Database (Supabase)
1. Create a Supabase project and run `schema.sql` in **SQL Editor**. Keep Row Level Security **enabled**.
2. Put the project URL and the **service_role** key in `.streamlit/secrets.toml` (server-side only, never commit it).
3. This schema replaces the older single-school tables. Use a fresh project or drop the old tables first.

## First run
1. Open the app, choose **Set up a new institution**, pick your institution type and create the administrator account.
2. Share the **invite code** (Admin > Teachers) with teachers and students.
3. Teachers register with the code, create classes and share the join link or QR code.
4. Students register with the code and a face photo (voice sample optional), then join a class.
5. Teachers take attendance by photo, voice or manually, correct any miss and save.

