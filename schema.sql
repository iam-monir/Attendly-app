-- Attendly database schema (run once in Supabase > SQL Editor)

create table institutions (
  institution_id bigint generated always as identity primary key,
  name           text not null,
  type           text not null default 'College',
  class_term     text not null default 'Class',
  group_term     text not null default 'Section',
  period_term    text not null default 'Term',
  min_attendance int  not null default 75 check (min_attendance between 1 and 100),
  methods        jsonb not null default '{"face": true, "voice": true, "manual": true}',
  invite_code    text not null unique,
  created_at     timestamptz not null default now()
);

create table admins (
  admin_id       bigint generated always as identity primary key,
  institution_id bigint not null references institutions(institution_id) on delete cascade,
  username       text not null,
  password       text not null,
  name           text not null,
  unique (institution_id, username)
);

create table teachers (
  teacher_id     bigint generated always as identity primary key,
  institution_id bigint not null references institutions(institution_id) on delete cascade,
  username       text not null,
  password       text not null,
  name           text not null,
  unique (institution_id, username)
);

create table students (
  student_id      bigint generated always as identity primary key,
  institution_id  bigint not null references institutions(institution_id) on delete cascade,
  name            text not null,
  roll_no         text,
  username        text,
  password        text,
  face_embedding  jsonb,
  voice_embedding jsonb,
  unique (institution_id, username)
);

create table subjects (
  subject_id     bigint generated always as identity primary key,
  institution_id bigint not null references institutions(institution_id) on delete cascade,
  teacher_id     bigint references teachers(teacher_id) on delete set null,
  subject_code   text not null,
  name           text not null,
  section        text not null default '',
  department     text not null default 'General',
  unique (institution_id, subject_code)
);

create table subject_students (
  student_id bigint references students(student_id) on delete cascade,
  subject_id bigint references subjects(subject_id) on delete cascade,
  primary key (student_id, subject_id)
);

create table attendance_logs (
  log_id     bigint generated always as identity primary key,
  student_id bigint not null references students(student_id) on delete cascade,
  subject_id bigint not null references subjects(subject_id) on delete cascade,
  timestamp  timestamp not null,
  is_present boolean not null default false
);

create index on attendance_logs (subject_id, timestamp);
create index on attendance_logs (student_id);
create index on students (institution_id);
create index on subjects (institution_id);

-- Security: keep RLS ON with no public policies. The app talks to Supabase from the
-- server with the service_role key (stored only in Streamlit secrets), so nothing is public.
alter table institutions     enable row level security;
alter table admins           enable row level security;
alter table teachers         enable row level security;
alter table students         enable row level security;
alter table subjects         enable row level security;
alter table subject_students enable row level security;
alter table attendance_logs  enable row level security;
