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

