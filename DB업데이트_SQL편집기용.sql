-- ================================================================
-- 곡반정와드 통합 사이트(gokbanjung) 데이터 창고 업데이트
-- 사용법: Neon → 연결한 프로젝트 → SQL Editor → New query
--         → 이 파일 내용을 전부 붙여 넣기 → Run
-- 기존 기록은 지우거나 고치지 않습니다. 새 표와 2027년 신약 52주를 더하고,
-- 주차 번호 한도만 52에서 104로 늘립니다. 두 번 실행해도 안전합니다.
-- 마지막 결과 칸에 "완료: ..." 가 나오면 성공입니다.
-- ================================================================

-- 20260927000000_ward_community.sql
-- gokbanjung: ward calendar + shared study prompts. Additive only; the
-- server reads and writes these tables through privileged transactions.
create table if not exists ggc.event_managers(
 actor_id uuid not null references ggc.actors(id) on delete cascade,
 organization text not null check(organization in ('all','primary','relief','elders','youth','sunday-school')),
 created_by uuid references ggc.actors(id) on delete set null,
 created_at timestamptz not null default now(),
 primary key(actor_id,organization)
);
create table if not exists ggc.events(
 id uuid primary key default gen_random_uuid(),
 slug text not null unique default substr(replace(gen_random_uuid()::text,'-',''),1,12) check(slug ~ '^[a-f0-9]{12}$'),
 title text not null check(char_length(btrim(title)) between 1 and 160),
 description text not null default '' check(char_length(description)<=5000),
 starts_at timestamptz not null,
 ends_at timestamptz not null,
 location text check(location is null or char_length(btrim(location)) between 1 and 300),
 organizations text[] not null check(cardinality(organizations) between 1 and 6 and organizations <@ array['all','primary','relief','elders','youth','sunday-school']::text[]),
 status text not null default 'draft' check(status in ('draft','published','cancelled')),
 poster_path text check(poster_path is null or poster_path ~ '^events/[a-f0-9-]{36}\.(webp|png|jpg)$'),
 created_by uuid references ggc.actors(id) on delete set null,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 check(ends_at>starts_at)
);
create index if not exists events_time on ggc.events(starts_at,ends_at);
create table if not exists ggc.prompts(
 id uuid primary key default gen_random_uuid(),
 slug text not null unique default substr(replace(gen_random_uuid()::text,'-',''),1,12) check(slug ~ '^[a-f0-9]{12}$'),
 title text not null check(char_length(btrim(title)) between 1 and 160),
 question text not null check(char_length(btrim(question)) between 1 and 3000),
 reading_text text not null default '' check(char_length(reading_text)<=10000),
 source_url text check(source_url is null or (char_length(source_url)<=4096 and source_url ~ '^https://[^/@[:space:]]+([/?#][^[:space:]]*)?$')),
 reference_label text check(reference_label is null or char_length(btrim(reference_label)) between 1 and 200),
 week integer check(week is null or week between 1 and 52),
 author text not null check(char_length(btrim(author)) between 1 and 50),
 poster_path text check(poster_path is null or poster_path ~ '^prompts/[a-f0-9-]{36}\.(webp|png|jpg)$'),
 created_by uuid not null references ggc.actors(id) on delete cascade,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now()
);
create index if not exists prompts_created on ggc.prompts(created_at desc);
create index if not exists prompts_week on ggc.prompts(week);
create table if not exists ggc.prompt_replies(
 id uuid primary key,
 prompt_id uuid not null references ggc.prompts(id) on delete cascade,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 author text not null check(char_length(btrim(author)) between 1 and 50),
 body text not null check(char_length(btrim(body)) between 1 and 3000),
 status text not null default 'published' check(status in ('published','hidden')),
 created_at timestamptz not null default now()
);
create index if not exists prompt_replies_prompt on ggc.prompt_replies(prompt_id,created_at);
create table if not exists ggc.prompt_reply_comments(
 id uuid primary key,
 reply_id uuid not null references ggc.prompt_replies(id) on delete cascade,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 author text not null check(char_length(btrim(author)) between 1 and 50),
 body text not null check(char_length(btrim(body)) between 1 and 1500),
 created_at timestamptz not null default now()
);
create index if not exists prompt_reply_comments_reply on ggc.prompt_reply_comments(reply_id,created_at);
create table if not exists ggc.prompt_reply_reactions(
 reply_id uuid not null references ggc.prompt_replies(id) on delete cascade,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 created_at timestamptz not null default now(),
 primary key(reply_id,owner_id)
);
alter table ggc.event_managers enable row level security;
alter table ggc.events enable row level security;
alter table ggc.prompts enable row level security;
alter table ggc.prompt_replies enable row level security;
alter table ggc.prompt_reply_comments enable row level security;
alter table ggc.prompt_reply_reactions enable row level security;
revoke all on ggc.event_managers,ggc.events,ggc.prompts,ggc.prompt_replies,ggc.prompt_reply_comments,ggc.prompt_reply_reactions from anon,authenticated;

-- 20260928000000_notes.sql
-- gokbanjung phase 2: notes on scripture verses and on uploaded lesson text.
-- Additive only; the server reads and writes these tables through privileged
-- transactions with explicit permission checks.
create table if not exists ggc.verse_notes(
 id uuid primary key,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 book_id text not null check(book_id ~ '^[a-z-]+/[a-z0-9-]+$'),
 chapter integer not null check(chapter between 1 and 200),
 verse_start integer not null check(verse_start between 1 and 200),
 verse_end integer not null check(verse_end between 1 and 200),
 quote text not null default '' check(char_length(quote)<=200),
 body text not null check(char_length(btrim(body)) between 1 and 3000),
 author text not null check(char_length(btrim(author)) between 1 and 50),
 week integer check(week is null or week between 1 and 52),
 status text not null default 'published' check(status in ('published','hidden')),
 created_at timestamptz not null default now(),
 check(verse_end>=verse_start)
);
create index if not exists verse_notes_place on ggc.verse_notes(book_id,chapter,verse_start);
create table if not exists ggc.verse_note_reactions(
 note_id uuid not null references ggc.verse_notes(id) on delete cascade,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 created_at timestamptz not null default now(),
 primary key(note_id,owner_id)
);
create table if not exists ggc.verse_note_comments(
 id uuid primary key,
 note_id uuid not null references ggc.verse_notes(id) on delete cascade,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 author text not null check(char_length(btrim(author)) between 1 and 50),
 body text not null check(char_length(btrim(body)) between 1 and 1500),
 created_at timestamptz not null default now()
);
create index if not exists verse_note_comments_note on ggc.verse_note_comments(note_id,created_at);

create table if not exists ggc.lesson_texts(
 id uuid primary key default gen_random_uuid(),
 week integer not null check(week between 1 and 52),
 lang text not null check(lang in ('ko','en')),
 title text not null check(char_length(btrim(title)) between 1 and 200),
 body_markdown text not null check(char_length(btrim(body_markdown)) between 1 and 204800),
 source_url text not null check(char_length(source_url)<=4096 and source_url ~ '^https://[^/@[:space:]]+([/?#][^[:space:]]*)?$'),
 rights_note text not null check(char_length(btrim(rights_note)) between 1 and 300),
 confirmed_by uuid not null references ggc.actors(id),
 status text not null default 'draft' check(status in ('draft','published')),
 version integer not null default 1 check(version>=1),
 created_by uuid references ggc.actors(id) on delete set null,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 unique(week,lang,version)
);
create table if not exists ggc.text_notes(
 id uuid primary key,
 lesson_text_id uuid not null references ggc.lesson_texts(id) on delete cascade,
 version integer not null,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 anchor jsonb not null check(octet_length(anchor::text)<=8192),
 quote text not null check(char_length(btrim(quote)) between 1 and 300),
 body text not null check(char_length(btrim(body)) between 1 and 3000),
 author text not null check(char_length(btrim(author)) between 1 and 50),
 status text not null default 'published' check(status in ('published','hidden')),
 created_at timestamptz not null default now()
);
create index if not exists text_notes_text on ggc.text_notes(lesson_text_id,created_at);
create table if not exists ggc.text_note_reactions(
 note_id uuid not null references ggc.text_notes(id) on delete cascade,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 created_at timestamptz not null default now(),
 primary key(note_id,owner_id)
);
create table if not exists ggc.text_note_comments(
 id uuid primary key,
 note_id uuid not null references ggc.text_notes(id) on delete cascade,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 author text not null check(char_length(btrim(author)) between 1 and 50),
 body text not null check(char_length(btrim(body)) between 1 and 1500),
 created_at timestamptz not null default now()
);
create index if not exists text_note_comments_note on ggc.text_note_comments(note_id,created_at);

alter table ggc.verse_notes enable row level security;
alter table ggc.verse_note_reactions enable row level security;
alter table ggc.verse_note_comments enable row level security;
alter table ggc.lesson_texts enable row level security;
alter table ggc.text_notes enable row level security;
alter table ggc.text_note_reactions enable row level security;
alter table ggc.text_note_comments enable row level security;
revoke all on ggc.verse_notes,ggc.verse_note_reactions,ggc.verse_note_comments,ggc.lesson_texts,ggc.text_notes,ggc.text_note_reactions,ggc.text_note_comments from anon,authenticated;

-- 20260929000000_daily_insights.sql
-- gokbanjung: teacher overrides for the automatic "오늘의 Insight" card.
-- Additive only.
create table if not exists ggc.daily_insights(
 day date primary key,
 title text not null default '' check(char_length(title)<=120),
 question text not null check(char_length(btrim(question)) between 1 and 500),
 topic text not null default '' check(char_length(topic)<=200),
 message text not null default '' check(char_length(message)<=600),
 image_path text check(image_path is null or image_path ~ '^insights/[a-f0-9-]{36}\.(webp|png|jpg)$'),
 updated_by uuid references ggc.actors(id) on delete set null,
 updated_at timestamptz not null default now()
);
alter table ggc.daily_insights enable row level security;
revoke all on ggc.daily_insights from anon,authenticated;

-- 20261018010000_study_community.sql
-- Add metadata and reader thoughts without altering existing prompt tables.
create table if not exists ggc.study_prompt_assignments (
 prompt_id uuid primary key references ggc.prompts(id) on delete cascade,
 week integer not null check (week between 1 and 52),
 day integer not null check (day between 1 and 7),
 updated_at timestamptz not null default now(),
 unique(week,day)
);
create table if not exists ggc.study_range_thoughts (
 id uuid primary key,
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 week integer not null check (week between 1 and 52),
 day integer not null check (day between 1 and 7),
 track text not null check (track in ('adult','family')),
 source_path text not null check (source_path ~ '^/study/[a-zA-Z0-9/_-]+$' and source_path not like '%//%'),
 anchor text not null check (char_length(anchor) between 1 and 200 and anchor ~ '^[a-zA-Z0-9][a-zA-Z0-9_,.-]*$'),
 label text not null check (char_length(btrim(label)) between 1 and 200),
 body text not null check (char_length(btrim(body)) between 1 and 3000),
 author text not null check (char_length(btrim(author)) between 1 and 50),
 visibility text not null check (visibility in ('public','private')),
 created_at timestamptz not null default now()
);
create index if not exists study_range_place on ggc.study_range_thoughts(week,source_path,anchor,created_at);
alter table ggc.study_prompt_assignments enable row level security;
alter table ggc.study_range_thoughts enable row level security;
-- Access only through the authenticated server API, which filters private rows.
revoke all on ggc.study_prompt_assignments,ggc.study_range_thoughts from anon,authenticated;

-- 20261018020000_study_material_progress.sql
-- Additive, server-only self-reported progress. Question replies are independent.
create table if not exists ggc.study_material_progress (
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 week int not null check (week between 1 and 52),
 day int not null check (day between 1 and 7),
 track text not null check (track in ('adult','family')),
 task_id text not null,
 updated_at timestamptz not null default now(),
 primary key(owner_id,week,day,track,task_id)
);
alter table ggc.study_material_progress enable row level security;
revoke all on ggc.study_material_progress from anon,authenticated;
-- Material-based completion is independent of legacy reflections and rewards.
create table if not exists ggc.study_day_completion (
 owner_id uuid not null references ggc.actors(id) on delete cascade,
 week int not null,
 day int not null,
 primary key(owner_id,week,day)
);
alter table ggc.study_day_completion enable row level security;
revoke all on ggc.study_day_completion from anon,authenticated;

-- 20261019030000_database_file_storage.sql
-- Small files stay in the existing Postgres database. Only the server role can
-- access bytes. The download route permits public posters and admin documents.
create table if not exists ggc.stored_files (
  bucket text not null check (bucket in ('posters','materials')),
  path text not null check (length(path) between 1 and 300),
  created_by uuid not null references ggc.actors(id),
  filename text not null check (length(filename) between 1 and 255),
  content_type text not null,
  bytes bytea not null,
  created_at timestamptz not null default now(),
  primary key (bucket,path),
  check (octet_length(bytes) between 1 and 4194304),
  check (bucket <> 'posters' or (
    octet_length(bytes) <= 2097152
    and content_type in ('image/png','image/jpeg','image/webp')
  ))
);
alter table ggc.stored_files enable row level security;
revoke all on ggc.stored_files from public, anon, authenticated;

-- 20261019040000_database_auth.sql
-- Better Auth tables are server-only. Existing application identities stay in ggc.
create table if not exists public.ggc_auth_user (
  id text primary key,
  name text not null,
  email text not null unique,
  "emailVerified" boolean not null default false,
  image text,
  "createdAt" timestamptz not null default now(),
  "updatedAt" timestamptz not null default now()
);
create unique index if not exists ggc_auth_user_email_lower on public.ggc_auth_user(lower(email));
create table if not exists public.ggc_auth_session (
  id text primary key,
  "expiresAt" timestamptz not null,
  token text not null unique,
  "createdAt" timestamptz not null default now(),
  "updatedAt" timestamptz not null default now(),
  "ipAddress" text,
  "userAgent" text,
  "userId" text not null references public.ggc_auth_user(id) on delete cascade
);
create index if not exists ggc_auth_session_user on public.ggc_auth_session("userId");
create table if not exists public.ggc_auth_account (
  id text primary key,
  "accountId" text not null,
  "providerId" text not null,
  "userId" text not null references public.ggc_auth_user(id) on delete cascade,
  "accessToken" text,
  "refreshToken" text,
  "idToken" text,
  "accessTokenExpiresAt" timestamptz,
  "refreshTokenExpiresAt" timestamptz,
  scope text,
  password text,
  "createdAt" timestamptz not null default now(),
  "updatedAt" timestamptz not null default now(),
  unique("providerId", "accountId")
);
create index if not exists ggc_auth_account_user on public.ggc_auth_account("userId");
create table if not exists public.ggc_auth_verification (
  id text primary key,
  identifier text not null,
  value text not null,
  "expiresAt" timestamptz not null,
  "createdAt" timestamptz not null default now(),
  "updatedAt" timestamptz not null default now()
);
create index if not exists ggc_auth_verification_identifier on public.ggc_auth_verification(identifier);
alter table public.ggc_auth_user enable row level security;
alter table public.ggc_auth_session enable row level security;
alter table public.ggc_auth_account enable row level security;
alter table public.ggc_auth_verification enable row level security;
revoke all on public.ggc_auth_user, public.ggc_auth_session, public.ggc_auth_account, public.ggc_auth_verification from public, anon, authenticated;
-- A stable server-only signing key avoids per-instance secrets on serverless hosts.
-- BETTER_AUTH_SECRET may override it. Never grant this table to browser roles.
create table if not exists public.ggc_auth_config (
  id text primary key check (id='session_secret'),
  value text not null check (length(value)>=32)
);
alter table public.ggc_auth_config enable row level security;
revoke all on public.ggc_auth_config from public, anon, authenticated;

-- 20261122233236_study_learning_points.sql
create table if not exists ggc.study_point_events (
  owner_id uuid not null references ggc.actors(id) on delete cascade,
  course_id text not null references ggc.courses(id),
  week integer not null references ggc.weeks(id),
  day integer not null check (day between 1 and 7),
  kind text not null check (kind in ('reading', 'thought')),
  earned_at timestamptz not null default now(),
  primary key (owner_id, week, day, kind)
);

alter table ggc.study_point_events enable row level security;
revoke all on ggc.study_point_events from public, anon, authenticated;

create index if not exists study_point_events_course_reading
  on ggc.study_point_events (course_id, earned_at)
  where kind = 'reading';

-- 20261227090000_new_testament_2027.sql
-- 2027 New Testament weeks. Records are keyed by week number alone, so the new
-- year continues as weeks 53-104 instead of reusing 1-52. Only the upper limit of
-- the week checks changes; no row is updated or deleted. Safe to run twice.
alter table ggc.prompts drop constraint if exists prompts_week_check;
alter table ggc.prompts add constraint prompts_week_check check (week is null or week between 1 and 104);
alter table ggc.verse_notes drop constraint if exists verse_notes_week_check;
alter table ggc.verse_notes add constraint verse_notes_week_check check (week is null or week between 1 and 104);
alter table ggc.lesson_texts drop constraint if exists lesson_texts_week_check;
alter table ggc.lesson_texts add constraint lesson_texts_week_check check (week between 1 and 104);
alter table ggc.study_prompt_assignments drop constraint if exists study_prompt_assignments_week_check;
alter table ggc.study_prompt_assignments add constraint study_prompt_assignments_week_check check (week between 1 and 104);
alter table ggc.study_range_thoughts drop constraint if exists study_range_thoughts_week_check;
alter table ggc.study_range_thoughts add constraint study_range_thoughts_week_check check (week between 1 and 104);
alter table ggc.study_material_progress drop constraint if exists study_material_progress_week_check;
alter table ggc.study_material_progress add constraint study_material_progress_week_check check (week between 1 and 104);
alter table ggc.lesson_materials drop constraint if exists lesson_materials_weeks_check;
alter table ggc.lesson_materials add constraint lesson_materials_weeks_check check (cardinality(weeks) between 1 and 104 and 1<=all(weeks) and 104>=all(weeks));

-- A brand-new database receives every week from seed.sql after the migrations.
insert into ggc.weeks(id,course_id,data,status)
select v.id,'old-testament-2026',v.data,'published' from (values
(53,'{"number":53,"start":"2026-12-28","end":"2027-01-03","reference":{"ko":"마태복음 1장; 누가복음 1장","en":"Matthew 1; Luke 1"},"title":{"ko":"“말씀대로 내게 이루어지이다”","en":"“Be It unto Me According to Thy Word”"},"sourcePage":9,"pdfPage":18,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/01?lang=kor"}'::jsonb),
(54,'{"number":54,"start":"2027-01-04","end":"2027-01-10","reference":{"ko":"마태복음 2장; 누가복음 2장","en":"Matthew 2; Luke 2"},"title":{"ko":"우리가 그에게 경배하러 왔노라","en":"We Have Come to Worship Him"},"sourcePage":15,"pdfPage":24,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/02?lang=kor"}'::jsonb),
(55,'{"number":55,"start":"2027-01-11","end":"2027-01-17","reference":{"ko":"요한복음 1장","en":"John 1"},"title":{"ko":"“우리가 메시야를 만났다”","en":"“We Have Found the Messiah”"},"sourcePage":21,"pdfPage":30,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/03?lang=kor"}'::jsonb),
(56,'{"number":56,"start":"2027-01-18","end":"2027-01-24","reference":{"ko":"마태복음 3장; 마가복음 1장; 누가복음 3장","en":"Matthew 3; Mark 1; Luke 3"},"title":{"ko":"“너희는 주의 길을 준비하라”","en":"“Prepare Ye the Way of the Lord”"},"sourcePage":27,"pdfPage":36,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/04?lang=kor"}'::jsonb),
(57,'{"number":57,"start":"2027-01-25","end":"2027-01-31","reference":{"ko":"마태복음 4장; 누가복음 4~5장","en":"Matthew 4; Luke 4–5"},"title":{"ko":"“주의 성령이 내게 임하셨으니”","en":"“The Spirit of the Lord Is upon Me”"},"sourcePage":33,"pdfPage":42,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/05?lang=kor"}'::jsonb),
(58,'{"number":58,"start":"2027-02-01","end":"2027-02-07","reference":{"ko":"요한복음 2~4장","en":"John 2–4"},"title":{"ko":"“너희는 거듭나야 하리라”","en":"“Ye Must Be Born Again”"},"sourcePage":39,"pdfPage":48,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/06?lang=kor"}'::jsonb),
(59,'{"number":59,"start":"2027-02-08","end":"2027-02-14","reference":{"ko":"마태복음 5장; 누가복음 6장","en":"Matthew 5; Luke 6"},"title":{"ko":"“너희에게 복이 있나니”","en":"“Blessed Are Ye”"},"sourcePage":45,"pdfPage":54,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/07?lang=kor"}'::jsonb),
(60,'{"number":60,"start":"2027-02-15","end":"2027-02-21","reference":{"ko":"마태복음 6~7장","en":"Matthew 6–7"},"title":{"ko":"“그 가르치시는 것이 권위 있는 자와 같고”","en":"“He Taught Them as One Having Authority”"},"sourcePage":51,"pdfPage":60,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/08?lang=kor"}'::jsonb),
(61,'{"number":61,"start":"2027-02-22","end":"2027-02-28","reference":{"ko":"마태복음 8장; 마가복음 2~4장; 누가복음 7장","en":"Matthew 8; Mark 2–4; Luke 7"},"title":{"ko":"“네 믿음이 너를 구원하였으니”","en":"“Thy Faith Hath Saved Thee”"},"sourcePage":57,"pdfPage":66,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/09?lang=kor"}'::jsonb),
(62,'{"number":62,"start":"2027-03-01","end":"2027-03-07","reference":{"ko":"마태복음 9~10장; 마가복음 5장; 누가복음 9장","en":"Matthew 9–10; Mark 5; Luke 9"},"title":{"ko":"“예수께서 이 열둘을 내보내시며”","en":"“These Twelve Jesus Sent Forth”"},"sourcePage":63,"pdfPage":72,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/10?lang=kor"}'::jsonb),
(63,'{"number":63,"start":"2027-03-08","end":"2027-03-14","reference":{"ko":"마태복음 11~12장; 누가복음 11장","en":"Matthew 11–12; Luke 11"},"title":{"ko":"“내가 너희를 쉬게 하리라”","en":"“I Will Give You Rest”"},"sourcePage":69,"pdfPage":78,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/11?lang=kor"}'::jsonb),
(64,'{"number":64,"start":"2027-03-15","end":"2027-03-21","reference":{"ko":"마태복음 13장; 누가복음 8장; 13장","en":"Matthew 13; Luke 8; 13"},"title":{"ko":"“하나님의 나라가 무엇과 같을까”","en":"“What Is the Kingdom of God Like?”"},"sourcePage":75,"pdfPage":84,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/12?lang=kor"}'::jsonb),
(65,'{"number":65,"start":"2027-03-22","end":"2027-03-28","reference":{"ko":"부활절 주간","en":"Easter"},"title":{"ko":"“사망아 너의 승리가 어디 있느냐”","en":"“O Grave, Where Is Thy Victory?”"},"sourcePage":81,"pdfPage":90,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/14?lang=kor"}'::jsonb),
(66,'{"number":66,"start":"2027-03-29","end":"2027-04-04","reference":{"ko":"마태복음 14장; 마가복음 6장; 요한복음 5~6장","en":"Matthew 14; Mark 6; John 5–6"},"title":{"ko":"“두려워하지 말라”","en":"“Be Not Afraid”"},"sourcePage":87,"pdfPage":96,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/13?lang=kor"}'::jsonb),
(67,'{"number":67,"start":"2027-04-05","end":"2027-04-11","reference":{"ko":"마태복음 15~17장; 마가복음 7~9장","en":"Matthew 15–17; Mark 7–9"},"title":{"ko":"“주는 그리스도시요”","en":"“Thou Art the Christ”"},"sourcePage":93,"pdfPage":102,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/15?lang=kor"}'::jsonb),
(68,'{"number":68,"start":"2027-04-12","end":"2027-04-18","reference":{"ko":"마태복음 18장; 누가복음 10장","en":"Matthew 18; Luke 10"},"title":{"ko":"“내가 무엇을 하여야 영생을 얻으리이까”","en":"“What Shall I Do to Inherit Eternal Life?”"},"sourcePage":99,"pdfPage":108,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/16?lang=kor"}'::jsonb),
(69,'{"number":69,"start":"2027-04-19","end":"2027-04-25","reference":{"ko":"요한복음 7~10장","en":"John 7–10"},"title":{"ko":"“나는 선한 목자라”","en":"“I Am the Good Shepherd”"},"sourcePage":105,"pdfPage":114,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/17?lang=kor"}'::jsonb),
(70,'{"number":70,"start":"2027-04-26","end":"2027-05-02","reference":{"ko":"누가복음 12~17장; 요한복음 11장","en":"Luke 12–17; John 11"},"title":{"ko":"“나와 함께 즐기자 나의 잃은 양을 찾아내었노라”","en":"“Rejoice with Me; for I Have Found My Sheep Which Was Lost”"},"sourcePage":111,"pdfPage":120,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/18?lang=kor"}'::jsonb),
(71,'{"number":71,"start":"2027-05-03","end":"2027-05-09","reference":{"ko":"마태복음 19~20장; 마가복음 10장; 누가복음 18장","en":"Matthew 19–20; Mark 10; Luke 18"},"title":{"ko":"“아직도 무엇이 부족하니이까”","en":"“What Lack I Yet?”"},"sourcePage":117,"pdfPage":126,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/19?lang=kor"}'::jsonb),
(72,'{"number":72,"start":"2027-05-10","end":"2027-05-16","reference":{"ko":"마태복음 21~23장; 마가복음 11장; 누가복음 19~20장; 요한복음 12장","en":"Matthew 21–23; Mark 11; Luke 19–20; John 12"},"title":{"ko":"“네 왕이 네게 임하나니”","en":"“Behold, Thy King Cometh”"},"sourcePage":123,"pdfPage":132,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/20?lang=kor"}'::jsonb),
(73,'{"number":73,"start":"2027-05-17","end":"2027-05-23","reference":{"ko":"조셉 스미스—마태 1장; 마태복음 24~25장; 마가복음 12~13장; 누가복음 21장","en":"Joseph Smith—Matthew 1; Matthew 24–25; Mark 12–13; Luke 21"},"title":{"ko":"“인자가 오리니”","en":"“The Son of Man Shall Come”"},"sourcePage":129,"pdfPage":138,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/21?lang=kor"}'::jsonb),
(74,'{"number":74,"start":"2027-05-24","end":"2027-05-30","reference":{"ko":"마태복음 26장; 마가복음 14장; 요한복음 13장","en":"Matthew 26; Mark 14; John 13"},"title":{"ko":"“기념하라”","en":"“In Remembrance”"},"sourcePage":135,"pdfPage":144,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/22?lang=kor"}'::jsonb),
(75,'{"number":75,"start":"2027-05-31","end":"2027-06-06","reference":{"ko":"요한복음 14~17장","en":"John 14–17"},"title":{"ko":"“나의 사랑 안에 거하라”","en":"“Continue Ye in My Love”"},"sourcePage":141,"pdfPage":150,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/23?lang=kor"}'::jsonb),
(76,'{"number":76,"start":"2027-06-07","end":"2027-06-13","reference":{"ko":"누가복음 22장; 요한복음 18장","en":"Luke 22; John 18"},"title":{"ko":"“내 원대로 마시옵고 아버지의 원대로 되기를 원하나이다”","en":"“Not My Will, but Thine, Be Done”"},"sourcePage":147,"pdfPage":156,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/24?lang=kor"}'::jsonb),
(77,'{"number":77,"start":"2027-06-14","end":"2027-06-20","reference":{"ko":"마태복음 27장; 마가복음 15장; 누가복음 23장; 요한복음 19장","en":"Matthew 27; Mark 15; Luke 23; John 19"},"title":{"ko":"“다 이루었다”","en":"“It Is Finished”"},"sourcePage":153,"pdfPage":162,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/25?lang=kor"}'::jsonb),
(78,'{"number":78,"start":"2027-06-21","end":"2027-06-27","reference":{"ko":"마태복음 28장; 마가복음 16장; 누가복음 24장; 요한복음 20~21장","en":"Matthew 28; Mark 16; Luke 24; John 20–21"},"title":{"ko":"“그가 … 살아나셨느니라”","en":"“He Is Risen”"},"sourcePage":159,"pdfPage":168,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/26?lang=kor"}'::jsonb),
(79,'{"number":79,"start":"2027-06-28","end":"2027-07-04","reference":{"ko":"사도행전 1~5장","en":"Acts 1–5"},"title":{"ko":"“너희가 … 내 증인이 되리라”","en":"“Ye Shall Be Witnesses unto Me”"},"sourcePage":165,"pdfPage":174,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/27?lang=kor"}'::jsonb),
(80,'{"number":80,"start":"2027-07-05","end":"2027-07-11","reference":{"ko":"사도행전 6~9장","en":"Acts 6–9"},"title":{"ko":"“제가 무엇을 하기를 원하시나이까?”","en":"“What Wilt Thou Have Me to Do?”"},"sourcePage":171,"pdfPage":180,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/28?lang=kor"}'::jsonb),
(81,'{"number":81,"start":"2027-07-12","end":"2027-07-18","reference":{"ko":"사도행전 10~15장","en":"Acts 10–15"},"title":{"ko":"“하나님의 말씀은 흥왕하여 더하더라”","en":"“The Word of God Grew and Multiplied”"},"sourcePage":177,"pdfPage":186,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/29?lang=kor"}'::jsonb),
(82,'{"number":82,"start":"2027-07-19","end":"2027-07-25","reference":{"ko":"사도행전 16~21장","en":"Acts 16–21"},"title":{"ko":"“하나님이 … 복음을 전하라고 우리를 부르셨음이라”","en":"“The Lord Had Called Us for to Preach the Gospel”"},"sourcePage":183,"pdfPage":192,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/30?lang=kor"}'::jsonb),
(83,'{"number":83,"start":"2027-07-26","end":"2027-08-01","reference":{"ko":"사도행전 22~28장","en":"Acts 22–28"},"title":{"ko":"“담대하라 네가 … 나의 일을 증언하였느니라”","en":"“Be of Good Cheer … : Thou Hast Testified of Me”"},"sourcePage":189,"pdfPage":198,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/31?lang=kor"}'::jsonb),
(84,'{"number":84,"start":"2027-08-02","end":"2027-08-08","reference":{"ko":"로마서 1~6장","en":"Romans 1–6"},"title":{"ko":"“구원을 주시는 하나님의 능력”","en":"“The Power of God unto Salvation”"},"sourcePage":197,"pdfPage":206,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/32?lang=kor"}'::jsonb),
(85,'{"number":85,"start":"2027-08-09","end":"2027-08-15","reference":{"ko":"로마서 7~16장","en":"Romans 7–16"},"title":{"ko":"“선으로 악을 이기라”","en":"“Overcome Evil with Good”"},"sourcePage":203,"pdfPage":212,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/33?lang=kor"}'::jsonb),
(86,'{"number":86,"start":"2027-08-16","end":"2027-08-22","reference":{"ko":"고린도전서 1~7장","en":"1 Corinthians 1–7"},"title":{"ko":"“온전히 합하라”","en":"“Be Perfectly Joined Together”"},"sourcePage":209,"pdfPage":218,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/34?lang=kor"}'::jsonb),
(87,'{"number":87,"start":"2027-08-23","end":"2027-08-29","reference":{"ko":"고린도전서 8~13장","en":"1 Corinthians 8–13"},"title":{"ko":"“너희는 그리스도의 몸이요”","en":"“Ye Are the Body of Christ”"},"sourcePage":215,"pdfPage":224,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/35?lang=kor"}'::jsonb),
(88,'{"number":88,"start":"2027-08-30","end":"2027-09-05","reference":{"ko":"고린도전서 14~16장","en":"1 Corinthians 14–16"},"title":{"ko":"“그리스도 안에서 모든 사람이 삶을 얻으리라”","en":"“In Christ Shall All Be Made Alive”"},"sourcePage":221,"pdfPage":230,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/36?lang=kor"}'::jsonb),
(89,'{"number":89,"start":"2027-09-06","end":"2027-09-12","reference":{"ko":"고린도후서 1~7장","en":"2 Corinthians 1–7"},"title":{"ko":"“너희는 하나님과 화목하라”","en":"“Be Ye Reconciled to God”"},"sourcePage":227,"pdfPage":236,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/37?lang=kor"}'::jsonb),
(90,'{"number":90,"start":"2027-09-13","end":"2027-09-19","reference":{"ko":"고린도후서 8~13장","en":"2 Corinthians 8–13"},"title":{"ko":"“하나님은 즐겨 내는 자를 사랑하시느니라”","en":"“God Loveth a Cheerful Giver”"},"sourcePage":233,"pdfPage":242,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/38?lang=kor"}'::jsonb),
(91,'{"number":91,"start":"2027-09-20","end":"2027-09-26","reference":{"ko":"갈라디아서","en":"Galatians"},"title":{"ko":"“성령을 따라 행하라”","en":"“Walk in the Spirit”"},"sourcePage":239,"pdfPage":248,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/39?lang=kor"}'::jsonb),
(92,'{"number":92,"start":"2027-09-27","end":"2027-10-03","reference":{"ko":"에베소서","en":"Ephesians"},"title":{"ko":"“다 그리스도 안에서 통일되게 하려 하심이라”","en":"“Gather Together in One All Things in Christ”"},"sourcePage":245,"pdfPage":254,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/40?lang=kor"}'::jsonb),
(93,'{"number":93,"start":"2027-10-04","end":"2027-10-10","reference":{"ko":"빌립보서; 골로새서","en":"Philippians; Colossians"},"title":{"ko":"“내게 능력 주시는 자 안에서 내가 모든 것을 할 수 있느니라”","en":"“I Can Do All Things Through Christ Which Strengtheneth Me”"},"sourcePage":251,"pdfPage":260,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/41?lang=kor"}'::jsonb),
(94,'{"number":94,"start":"2027-10-11","end":"2027-10-17","reference":{"ko":"데살로니가전서; 데살로니가후서","en":"1 Thessalonians; 2 Thessalonians"},"title":{"ko":"“너희 믿음이 부족한 것을 보충하게 하려 함이라”","en":"“Perfect That Which Is Lacking in Your Faith”"},"sourcePage":257,"pdfPage":266,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/42?lang=kor"}'::jsonb),
(95,'{"number":95,"start":"2027-10-18","end":"2027-10-24","reference":{"ko":"디모데전서; 디모데후서; 디도서; 빌레몬서","en":"1 Timothy; 2 Timothy; Titus; Philemon"},"title":{"ko":"“믿는 자에게 본이 되어”","en":"“Be Thou an Example of the Believers”"},"sourcePage":263,"pdfPage":272,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/43?lang=kor"}'::jsonb),
(96,'{"number":96,"start":"2027-10-25","end":"2027-10-31","reference":{"ko":"히브리서 1~6장","en":"Hebrews 1–6"},"title":{"ko":"“은혜의 보좌 앞에 담대히 나아가”","en":"“Come Boldly unto the Throne of Grace”"},"sourcePage":269,"pdfPage":278,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/44?lang=kor"}'::jsonb),
(97,'{"number":97,"start":"2027-11-01","end":"2027-11-07","reference":{"ko":"히브리서 7~13장","en":"Hebrews 7–13"},"title":{"ko":"“장래 좋은 일의 대제사장”","en":"“An High Priest of Good Things to Come”"},"sourcePage":275,"pdfPage":284,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/45?lang=kor"}'::jsonb),
(98,'{"number":98,"start":"2027-11-08","end":"2027-11-14","reference":{"ko":"야고보서","en":"James"},"title":{"ko":"“너희는 말씀을 행하는 자가 되고 듣기만 하는 … 자가 되지 말라”","en":"“Be Ye Doers of the Word, and Not Hearers Only”"},"sourcePage":281,"pdfPage":290,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/46?lang=kor"}'::jsonb),
(99,'{"number":99,"start":"2027-11-15","end":"2027-11-21","reference":{"ko":"베드로전서; 베드로후서","en":"1 Peter; 2 Peter"},"title":{"ko":"“말할 수 없는 영광스러운 즐거움으로 기뻐하니”","en":"“Rejoice with Joy Unspeakable and Full of Glory”"},"sourcePage":287,"pdfPage":296,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/47?lang=kor"}'::jsonb),
(100,'{"number":100,"start":"2027-11-22","end":"2027-11-28","reference":{"ko":"요한1서~요한3서; 유다서","en":"1 John; 2 John; 3 John; Jude"},"title":{"ko":"“하나님은 사랑이시라”","en":"“God Is Love”"},"sourcePage":293,"pdfPage":302,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/48?lang=kor"}'::jsonb),
(101,'{"number":101,"start":"2027-11-29","end":"2027-12-05","reference":{"ko":"요한계시록 1~5장","en":"Revelation 1–5"},"title":{"ko":"“어린 양에게 … 영광과 권능을 세세토록 돌릴지어다”","en":"“Glory, and Power, Be unto … the Lamb For Ever”"},"sourcePage":301,"pdfPage":310,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/49?lang=kor"}'::jsonb),
(102,'{"number":102,"start":"2027-12-06","end":"2027-12-12","reference":{"ko":"요한계시록 6~14장","en":"Revelation 6–14"},"title":{"ko":"“우리 형제들이 어린 양의 피로써 … 이겼으니”","en":"“They Overcame … by the Blood of the Lamb”"},"sourcePage":307,"pdfPage":316,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/50?lang=kor"}'::jsonb),
(103,'{"number":103,"start":"2027-12-13","end":"2027-12-19","reference":{"ko":"요한계시록 15~22장","en":"Revelation 15–22"},"title":{"ko":"“이기는 자는 이것들을 상속으로 받으리라”","en":"“He That Overcometh Shall Inherit All Things”"},"sourcePage":313,"pdfPage":322,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/51?lang=kor"}'::jsonb),
(104,'{"number":104,"start":"2027-12-20","end":"2027-12-26","reference":{"ko":"성탄절","en":"Christmas"},"title":{"ko":"“큰 기쁨의 좋은 소식”","en":"“Good Tidings of Great Joy”"},"sourcePage":319,"pdfPage":328,"status":"published","source":"2027 Come, Follow Me — New Testament (Korean)","sourceNote":null,"translationLabel":{"ko":"영어 제목은 공식 영어 교재의 제목입니다.","en":"English titles are from the official English manual."},"sourceUrl":"https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/52?lang=kor"}'::jsonb)
) as v(id,data)
where exists(select 1 from ggc.courses where id='old-testament-2026')
on conflict(id) do nothing;

insert into ggc.worksheets(course_id,week,items)
select 'old-testament-2026',w.id,'[{"ko":"가장 마음에 남은 구절","en":"A scripture that stayed with me"},{"ko":"그 이유","en":"Why it mattered"},{"ko":"새롭게 발견한 것","en":"Something I discovered"},{"ko":"아직 이해되지 않는 것","en":"A question I still have"},{"ko":"토론 전 나의 생각","en":"My thoughts before the discussion"},{"ko":"토론 후 달라진 생각","en":"How my thinking changed"},{"ko":"내 삶과의 연결","en":"A connection to my life"},{"ko":"이번 주 실천","en":"My practice this week"},{"ko":"한 문장으로 정리하기","en":"This week in one sentence"}]'::jsonb from ggc.weeks w where w.id between 53 and 104
on conflict(week) do nothing;

insert into ggc.daily_lessons(id,week,day,data)
select v.id,v.week,v.day,v.data from (values
('53-1',53,1,'{"reference":{"ko":"마태복음 1장","en":"Matthew 1"},"provenance":"suggested_daily_distribution","sourcePage":9}'::jsonb),
('53-2',53,2,'{"reference":{"ko":"마태복음 1장","en":"Matthew 1"},"provenance":"suggested_daily_distribution","sourcePage":9}'::jsonb),
('53-3',53,3,'{"reference":{"ko":"마태복음 1장","en":"Matthew 1"},"provenance":"suggested_daily_distribution","sourcePage":9}'::jsonb),
('53-4',53,4,'{"reference":{"ko":"누가복음 1장","en":"Luke 1"},"provenance":"suggested_daily_distribution","sourcePage":9}'::jsonb),
('53-5',53,5,'{"reference":{"ko":"누가복음 1장","en":"Luke 1"},"provenance":"suggested_daily_distribution","sourcePage":9}'::jsonb),
('53-6',53,6,'{"reference":{"ko":"누가복음 1장","en":"Luke 1"},"provenance":"suggested_daily_distribution","sourcePage":9}'::jsonb),
('53-7',53,7,'{"reference":{"ko":"마태복음 1장; 누가복음 1장","en":"Matthew 1; Luke 1"},"provenance":"suggested_daily_distribution","sourcePage":9}'::jsonb),
('54-1',54,1,'{"reference":{"ko":"마태복음 2장","en":"Matthew 2"},"provenance":"suggested_daily_distribution","sourcePage":15}'::jsonb),
('54-2',54,2,'{"reference":{"ko":"마태복음 2장","en":"Matthew 2"},"provenance":"suggested_daily_distribution","sourcePage":15}'::jsonb),
('54-3',54,3,'{"reference":{"ko":"마태복음 2장","en":"Matthew 2"},"provenance":"suggested_daily_distribution","sourcePage":15}'::jsonb),
('54-4',54,4,'{"reference":{"ko":"누가복음 2장","en":"Luke 2"},"provenance":"suggested_daily_distribution","sourcePage":15}'::jsonb),
('54-5',54,5,'{"reference":{"ko":"누가복음 2장","en":"Luke 2"},"provenance":"suggested_daily_distribution","sourcePage":15}'::jsonb),
('54-6',54,6,'{"reference":{"ko":"누가복음 2장","en":"Luke 2"},"provenance":"suggested_daily_distribution","sourcePage":15}'::jsonb),
('54-7',54,7,'{"reference":{"ko":"마태복음 2장; 누가복음 2장","en":"Matthew 2; Luke 2"},"provenance":"suggested_daily_distribution","sourcePage":15}'::jsonb),
('55-1',55,1,'{"reference":{"ko":"요한복음 1장","en":"John 1"},"provenance":"suggested_daily_distribution","sourcePage":21}'::jsonb),
('55-2',55,2,'{"reference":{"ko":"요한복음 1장","en":"John 1"},"provenance":"suggested_daily_distribution","sourcePage":21}'::jsonb),
('55-3',55,3,'{"reference":{"ko":"요한복음 1장","en":"John 1"},"provenance":"suggested_daily_distribution","sourcePage":21}'::jsonb),
('55-4',55,4,'{"reference":{"ko":"요한복음 1장","en":"John 1"},"provenance":"suggested_daily_distribution","sourcePage":21}'::jsonb),
('55-5',55,5,'{"reference":{"ko":"요한복음 1장","en":"John 1"},"provenance":"suggested_daily_distribution","sourcePage":21}'::jsonb),
('55-6',55,6,'{"reference":{"ko":"요한복음 1장","en":"John 1"},"provenance":"suggested_daily_distribution","sourcePage":21}'::jsonb),
('55-7',55,7,'{"reference":{"ko":"요한복음 1장","en":"John 1"},"provenance":"suggested_daily_distribution","sourcePage":21}'::jsonb),
('56-1',56,1,'{"reference":{"ko":"마태복음 3장","en":"Matthew 3"},"provenance":"suggested_daily_distribution","sourcePage":27}'::jsonb),
('56-2',56,2,'{"reference":{"ko":"마태복음 3장","en":"Matthew 3"},"provenance":"suggested_daily_distribution","sourcePage":27}'::jsonb),
('56-3',56,3,'{"reference":{"ko":"마가복음 1장","en":"Mark 1"},"provenance":"suggested_daily_distribution","sourcePage":27}'::jsonb),
('56-4',56,4,'{"reference":{"ko":"마가복음 1장","en":"Mark 1"},"provenance":"suggested_daily_distribution","sourcePage":27}'::jsonb),
('56-5',56,5,'{"reference":{"ko":"누가복음 3장","en":"Luke 3"},"provenance":"suggested_daily_distribution","sourcePage":27}'::jsonb),
('56-6',56,6,'{"reference":{"ko":"누가복음 3장","en":"Luke 3"},"provenance":"suggested_daily_distribution","sourcePage":27}'::jsonb),
('56-7',56,7,'{"reference":{"ko":"마태복음 3장; 마가복음 1장; 누가복음 3장","en":"Matthew 3; Mark 1; Luke 3"},"provenance":"suggested_daily_distribution","sourcePage":27}'::jsonb),
('57-1',57,1,'{"reference":{"ko":"마태복음 4장","en":"Matthew 4"},"provenance":"suggested_daily_distribution","sourcePage":33}'::jsonb),
('57-2',57,2,'{"reference":{"ko":"마태복음 4장","en":"Matthew 4"},"provenance":"suggested_daily_distribution","sourcePage":33}'::jsonb),
('57-3',57,3,'{"reference":{"ko":"누가복음 4장","en":"Luke 4"},"provenance":"suggested_daily_distribution","sourcePage":33}'::jsonb),
('57-4',57,4,'{"reference":{"ko":"누가복음 4장","en":"Luke 4"},"provenance":"suggested_daily_distribution","sourcePage":33}'::jsonb),
('57-5',57,5,'{"reference":{"ko":"누가복음 5장","en":"Luke 5"},"provenance":"suggested_daily_distribution","sourcePage":33}'::jsonb),
('57-6',57,6,'{"reference":{"ko":"누가복음 5장","en":"Luke 5"},"provenance":"suggested_daily_distribution","sourcePage":33}'::jsonb),
('57-7',57,7,'{"reference":{"ko":"마태복음 4장; 누가복음 4~5장","en":"Matthew 4; Luke 4–5"},"provenance":"suggested_daily_distribution","sourcePage":33}'::jsonb),
('58-1',58,1,'{"reference":{"ko":"요한복음 2장","en":"John 2"},"provenance":"suggested_daily_distribution","sourcePage":39}'::jsonb),
('58-2',58,2,'{"reference":{"ko":"요한복음 2장","en":"John 2"},"provenance":"suggested_daily_distribution","sourcePage":39}'::jsonb),
('58-3',58,3,'{"reference":{"ko":"요한복음 3장","en":"John 3"},"provenance":"suggested_daily_distribution","sourcePage":39}'::jsonb),
('58-4',58,4,'{"reference":{"ko":"요한복음 3장","en":"John 3"},"provenance":"suggested_daily_distribution","sourcePage":39}'::jsonb),
('58-5',58,5,'{"reference":{"ko":"요한복음 4장","en":"John 4"},"provenance":"suggested_daily_distribution","sourcePage":39}'::jsonb),
('58-6',58,6,'{"reference":{"ko":"요한복음 4장","en":"John 4"},"provenance":"suggested_daily_distribution","sourcePage":39}'::jsonb),
('58-7',58,7,'{"reference":{"ko":"요한복음 2~4장","en":"John 2–4"},"provenance":"suggested_daily_distribution","sourcePage":39}'::jsonb),
('59-1',59,1,'{"reference":{"ko":"마태복음 5장","en":"Matthew 5"},"provenance":"suggested_daily_distribution","sourcePage":45}'::jsonb),
('59-2',59,2,'{"reference":{"ko":"마태복음 5장","en":"Matthew 5"},"provenance":"suggested_daily_distribution","sourcePage":45}'::jsonb),
('59-3',59,3,'{"reference":{"ko":"마태복음 5장","en":"Matthew 5"},"provenance":"suggested_daily_distribution","sourcePage":45}'::jsonb),
('59-4',59,4,'{"reference":{"ko":"누가복음 6장","en":"Luke 6"},"provenance":"suggested_daily_distribution","sourcePage":45}'::jsonb),
('59-5',59,5,'{"reference":{"ko":"누가복음 6장","en":"Luke 6"},"provenance":"suggested_daily_distribution","sourcePage":45}'::jsonb),
('59-6',59,6,'{"reference":{"ko":"누가복음 6장","en":"Luke 6"},"provenance":"suggested_daily_distribution","sourcePage":45}'::jsonb),
('59-7',59,7,'{"reference":{"ko":"마태복음 5장; 누가복음 6장","en":"Matthew 5; Luke 6"},"provenance":"suggested_daily_distribution","sourcePage":45}'::jsonb),
('60-1',60,1,'{"reference":{"ko":"마태복음 6장","en":"Matthew 6"},"provenance":"suggested_daily_distribution","sourcePage":51}'::jsonb),
('60-2',60,2,'{"reference":{"ko":"마태복음 6장","en":"Matthew 6"},"provenance":"suggested_daily_distribution","sourcePage":51}'::jsonb),
('60-3',60,3,'{"reference":{"ko":"마태복음 6장","en":"Matthew 6"},"provenance":"suggested_daily_distribution","sourcePage":51}'::jsonb),
('60-4',60,4,'{"reference":{"ko":"마태복음 7장","en":"Matthew 7"},"provenance":"suggested_daily_distribution","sourcePage":51}'::jsonb),
('60-5',60,5,'{"reference":{"ko":"마태복음 7장","en":"Matthew 7"},"provenance":"suggested_daily_distribution","sourcePage":51}'::jsonb),
('60-6',60,6,'{"reference":{"ko":"마태복음 7장","en":"Matthew 7"},"provenance":"suggested_daily_distribution","sourcePage":51}'::jsonb),
('60-7',60,7,'{"reference":{"ko":"마태복음 6~7장","en":"Matthew 6–7"},"provenance":"suggested_daily_distribution","sourcePage":51}'::jsonb),
('61-1',61,1,'{"reference":{"ko":"마태복음 8장","en":"Matthew 8"},"provenance":"suggested_daily_distribution","sourcePage":57}'::jsonb),
('61-2',61,2,'{"reference":{"ko":"마태복음 8장","en":"Matthew 8"},"provenance":"suggested_daily_distribution","sourcePage":57}'::jsonb),
('61-3',61,3,'{"reference":{"ko":"마가복음 2장","en":"Mark 2"},"provenance":"suggested_daily_distribution","sourcePage":57}'::jsonb),
('61-4',61,4,'{"reference":{"ko":"마가복음 3장","en":"Mark 3"},"provenance":"suggested_daily_distribution","sourcePage":57}'::jsonb),
('61-5',61,5,'{"reference":{"ko":"마가복음 4장","en":"Mark 4"},"provenance":"suggested_daily_distribution","sourcePage":57}'::jsonb),
('61-6',61,6,'{"reference":{"ko":"누가복음 7장","en":"Luke 7"},"provenance":"suggested_daily_distribution","sourcePage":57}'::jsonb),
('61-7',61,7,'{"reference":{"ko":"마태복음 8장; 마가복음 2~4장; 누가복음 7장","en":"Matthew 8; Mark 2–4; Luke 7"},"provenance":"suggested_daily_distribution","sourcePage":57}'::jsonb),
('62-1',62,1,'{"reference":{"ko":"마태복음 9장","en":"Matthew 9"},"provenance":"suggested_daily_distribution","sourcePage":63}'::jsonb),
('62-2',62,2,'{"reference":{"ko":"마태복음 9장","en":"Matthew 9"},"provenance":"suggested_daily_distribution","sourcePage":63}'::jsonb),
('62-3',62,3,'{"reference":{"ko":"마태복음 10장","en":"Matthew 10"},"provenance":"suggested_daily_distribution","sourcePage":63}'::jsonb),
('62-4',62,4,'{"reference":{"ko":"마가복음 5장","en":"Mark 5"},"provenance":"suggested_daily_distribution","sourcePage":63}'::jsonb),
('62-5',62,5,'{"reference":{"ko":"마가복음 5장","en":"Mark 5"},"provenance":"suggested_daily_distribution","sourcePage":63}'::jsonb),
('62-6',62,6,'{"reference":{"ko":"누가복음 9장","en":"Luke 9"},"provenance":"suggested_daily_distribution","sourcePage":63}'::jsonb),
('62-7',62,7,'{"reference":{"ko":"마태복음 9~10장; 마가복음 5장; 누가복음 9장","en":"Matthew 9–10; Mark 5; Luke 9"},"provenance":"suggested_daily_distribution","sourcePage":63}'::jsonb),
('63-1',63,1,'{"reference":{"ko":"마태복음 11장","en":"Matthew 11"},"provenance":"suggested_daily_distribution","sourcePage":69}'::jsonb),
('63-2',63,2,'{"reference":{"ko":"마태복음 11장","en":"Matthew 11"},"provenance":"suggested_daily_distribution","sourcePage":69}'::jsonb),
('63-3',63,3,'{"reference":{"ko":"마태복음 12장","en":"Matthew 12"},"provenance":"suggested_daily_distribution","sourcePage":69}'::jsonb),
('63-4',63,4,'{"reference":{"ko":"마태복음 12장","en":"Matthew 12"},"provenance":"suggested_daily_distribution","sourcePage":69}'::jsonb),
('63-5',63,5,'{"reference":{"ko":"누가복음 11장","en":"Luke 11"},"provenance":"suggested_daily_distribution","sourcePage":69}'::jsonb),
('63-6',63,6,'{"reference":{"ko":"누가복음 11장","en":"Luke 11"},"provenance":"suggested_daily_distribution","sourcePage":69}'::jsonb),
('63-7',63,7,'{"reference":{"ko":"마태복음 11~12장; 누가복음 11장","en":"Matthew 11–12; Luke 11"},"provenance":"suggested_daily_distribution","sourcePage":69}'::jsonb),
('64-1',64,1,'{"reference":{"ko":"마태복음 13장","en":"Matthew 13"},"provenance":"suggested_daily_distribution","sourcePage":75}'::jsonb),
('64-2',64,2,'{"reference":{"ko":"마태복음 13장","en":"Matthew 13"},"provenance":"suggested_daily_distribution","sourcePage":75}'::jsonb),
('64-3',64,3,'{"reference":{"ko":"누가복음 8장","en":"Luke 8"},"provenance":"suggested_daily_distribution","sourcePage":75}'::jsonb),
('64-4',64,4,'{"reference":{"ko":"누가복음 8장","en":"Luke 8"},"provenance":"suggested_daily_distribution","sourcePage":75}'::jsonb),
('64-5',64,5,'{"reference":{"ko":"누가복음 13장","en":"Luke 13"},"provenance":"suggested_daily_distribution","sourcePage":75}'::jsonb),
('64-6',64,6,'{"reference":{"ko":"누가복음 13장","en":"Luke 13"},"provenance":"suggested_daily_distribution","sourcePage":75}'::jsonb),
('64-7',64,7,'{"reference":{"ko":"마태복음 13장; 누가복음 8장; 13장","en":"Matthew 13; Luke 8; 13"},"provenance":"suggested_daily_distribution","sourcePage":75}'::jsonb),
('65-1',65,1,'{"reference":{"ko":"부활절","en":"Easter"},"provenance":"suggested_daily_distribution","sourcePage":81}'::jsonb),
('65-2',65,2,'{"reference":{"ko":"부활절","en":"Easter"},"provenance":"suggested_daily_distribution","sourcePage":81}'::jsonb),
('65-3',65,3,'{"reference":{"ko":"부활절","en":"Easter"},"provenance":"suggested_daily_distribution","sourcePage":81}'::jsonb),
('65-4',65,4,'{"reference":{"ko":"부활절","en":"Easter"},"provenance":"suggested_daily_distribution","sourcePage":81}'::jsonb),
('65-5',65,5,'{"reference":{"ko":"부활절","en":"Easter"},"provenance":"suggested_daily_distribution","sourcePage":81}'::jsonb),
('65-6',65,6,'{"reference":{"ko":"부활절","en":"Easter"},"provenance":"suggested_daily_distribution","sourcePage":81}'::jsonb),
('65-7',65,7,'{"reference":{"ko":"부활절 주간","en":"Easter"},"provenance":"suggested_daily_distribution","sourcePage":81}'::jsonb),
('66-1',66,1,'{"reference":{"ko":"마태복음 14장","en":"Matthew 14"},"provenance":"suggested_daily_distribution","sourcePage":87}'::jsonb),
('66-2',66,2,'{"reference":{"ko":"마태복음 14장","en":"Matthew 14"},"provenance":"suggested_daily_distribution","sourcePage":87}'::jsonb),
('66-3',66,3,'{"reference":{"ko":"마가복음 6장","en":"Mark 6"},"provenance":"suggested_daily_distribution","sourcePage":87}'::jsonb),
('66-4',66,4,'{"reference":{"ko":"요한복음 5장","en":"John 5"},"provenance":"suggested_daily_distribution","sourcePage":87}'::jsonb),
('66-5',66,5,'{"reference":{"ko":"요한복음 5장","en":"John 5"},"provenance":"suggested_daily_distribution","sourcePage":87}'::jsonb),
('66-6',66,6,'{"reference":{"ko":"요한복음 6장","en":"John 6"},"provenance":"suggested_daily_distribution","sourcePage":87}'::jsonb),
('66-7',66,7,'{"reference":{"ko":"마태복음 14장; 마가복음 6장; 요한복음 5~6장","en":"Matthew 14; Mark 6; John 5–6"},"provenance":"suggested_daily_distribution","sourcePage":87}'::jsonb),
('67-1',67,1,'{"reference":{"ko":"마태복음 15장","en":"Matthew 15"},"provenance":"suggested_daily_distribution","sourcePage":93}'::jsonb),
('67-2',67,2,'{"reference":{"ko":"마태복음 16장","en":"Matthew 16"},"provenance":"suggested_daily_distribution","sourcePage":93}'::jsonb),
('67-3',67,3,'{"reference":{"ko":"마태복음 17장","en":"Matthew 17"},"provenance":"suggested_daily_distribution","sourcePage":93}'::jsonb),
('67-4',67,4,'{"reference":{"ko":"마가복음 7장","en":"Mark 7"},"provenance":"suggested_daily_distribution","sourcePage":93}'::jsonb),
('67-5',67,5,'{"reference":{"ko":"마가복음 8장","en":"Mark 8"},"provenance":"suggested_daily_distribution","sourcePage":93}'::jsonb),
('67-6',67,6,'{"reference":{"ko":"마가복음 9장","en":"Mark 9"},"provenance":"suggested_daily_distribution","sourcePage":93}'::jsonb),
('67-7',67,7,'{"reference":{"ko":"마태복음 15~17장; 마가복음 7~9장","en":"Matthew 15–17; Mark 7–9"},"provenance":"suggested_daily_distribution","sourcePage":93}'::jsonb),
('68-1',68,1,'{"reference":{"ko":"마태복음 18장","en":"Matthew 18"},"provenance":"suggested_daily_distribution","sourcePage":99}'::jsonb),
('68-2',68,2,'{"reference":{"ko":"마태복음 18장","en":"Matthew 18"},"provenance":"suggested_daily_distribution","sourcePage":99}'::jsonb),
('68-3',68,3,'{"reference":{"ko":"마태복음 18장","en":"Matthew 18"},"provenance":"suggested_daily_distribution","sourcePage":99}'::jsonb),
('68-4',68,4,'{"reference":{"ko":"누가복음 10장","en":"Luke 10"},"provenance":"suggested_daily_distribution","sourcePage":99}'::jsonb),
('68-5',68,5,'{"reference":{"ko":"누가복음 10장","en":"Luke 10"},"provenance":"suggested_daily_distribution","sourcePage":99}'::jsonb),
('68-6',68,6,'{"reference":{"ko":"누가복음 10장","en":"Luke 10"},"provenance":"suggested_daily_distribution","sourcePage":99}'::jsonb),
('68-7',68,7,'{"reference":{"ko":"마태복음 18장; 누가복음 10장","en":"Matthew 18; Luke 10"},"provenance":"suggested_daily_distribution","sourcePage":99}'::jsonb),
('69-1',69,1,'{"reference":{"ko":"요한복음 7장","en":"John 7"},"provenance":"suggested_daily_distribution","sourcePage":105}'::jsonb),
('69-2',69,2,'{"reference":{"ko":"요한복음 7장","en":"John 7"},"provenance":"suggested_daily_distribution","sourcePage":105}'::jsonb),
('69-3',69,3,'{"reference":{"ko":"요한복음 8장","en":"John 8"},"provenance":"suggested_daily_distribution","sourcePage":105}'::jsonb),
('69-4',69,4,'{"reference":{"ko":"요한복음 9장","en":"John 9"},"provenance":"suggested_daily_distribution","sourcePage":105}'::jsonb),
('69-5',69,5,'{"reference":{"ko":"요한복음 9장","en":"John 9"},"provenance":"suggested_daily_distribution","sourcePage":105}'::jsonb),
('69-6',69,6,'{"reference":{"ko":"요한복음 10장","en":"John 10"},"provenance":"suggested_daily_distribution","sourcePage":105}'::jsonb),
('69-7',69,7,'{"reference":{"ko":"요한복음 7~10장","en":"John 7–10"},"provenance":"suggested_daily_distribution","sourcePage":105}'::jsonb),
('70-1',70,1,'{"reference":{"ko":"누가복음 12장","en":"Luke 12"},"provenance":"suggested_daily_distribution","sourcePage":111}'::jsonb),
('70-2',70,2,'{"reference":{"ko":"누가복음 13장","en":"Luke 13"},"provenance":"suggested_daily_distribution","sourcePage":111}'::jsonb),
('70-3',70,3,'{"reference":{"ko":"누가복음 14장","en":"Luke 14"},"provenance":"suggested_daily_distribution","sourcePage":111}'::jsonb),
('70-4',70,4,'{"reference":{"ko":"누가복음 15장","en":"Luke 15"},"provenance":"suggested_daily_distribution","sourcePage":111}'::jsonb),
('70-5',70,5,'{"reference":{"ko":"누가복음 16장","en":"Luke 16"},"provenance":"suggested_daily_distribution","sourcePage":111}'::jsonb),
('70-6',70,6,'{"reference":{"ko":"누가복음 17장; 요한복음 11장","en":"Luke 17; John 11"},"provenance":"suggested_daily_distribution","sourcePage":111}'::jsonb),
('70-7',70,7,'{"reference":{"ko":"누가복음 12~17장; 요한복음 11장","en":"Luke 12–17; John 11"},"provenance":"suggested_daily_distribution","sourcePage":111}'::jsonb),
('71-1',71,1,'{"reference":{"ko":"마태복음 19장","en":"Matthew 19"},"provenance":"suggested_daily_distribution","sourcePage":117}'::jsonb),
('71-2',71,2,'{"reference":{"ko":"마태복음 19장","en":"Matthew 19"},"provenance":"suggested_daily_distribution","sourcePage":117}'::jsonb),
('71-3',71,3,'{"reference":{"ko":"마태복음 20장","en":"Matthew 20"},"provenance":"suggested_daily_distribution","sourcePage":117}'::jsonb),
('71-4',71,4,'{"reference":{"ko":"마가복음 10장","en":"Mark 10"},"provenance":"suggested_daily_distribution","sourcePage":117}'::jsonb),
('71-5',71,5,'{"reference":{"ko":"마가복음 10장","en":"Mark 10"},"provenance":"suggested_daily_distribution","sourcePage":117}'::jsonb),
('71-6',71,6,'{"reference":{"ko":"누가복음 18장","en":"Luke 18"},"provenance":"suggested_daily_distribution","sourcePage":117}'::jsonb),
('71-7',71,7,'{"reference":{"ko":"마태복음 19~20장; 마가복음 10장; 누가복음 18장","en":"Matthew 19–20; Mark 10; Luke 18"},"provenance":"suggested_daily_distribution","sourcePage":117}'::jsonb),
('72-1',72,1,'{"reference":{"ko":"마태복음 21장","en":"Matthew 21"},"provenance":"suggested_daily_distribution","sourcePage":123}'::jsonb),
('72-2',72,2,'{"reference":{"ko":"마태복음 22장","en":"Matthew 22"},"provenance":"suggested_daily_distribution","sourcePage":123}'::jsonb),
('72-3',72,3,'{"reference":{"ko":"마태복음 23장","en":"Matthew 23"},"provenance":"suggested_daily_distribution","sourcePage":123}'::jsonb),
('72-4',72,4,'{"reference":{"ko":"마가복음 11장","en":"Mark 11"},"provenance":"suggested_daily_distribution","sourcePage":123}'::jsonb),
('72-5',72,5,'{"reference":{"ko":"누가복음 19장","en":"Luke 19"},"provenance":"suggested_daily_distribution","sourcePage":123}'::jsonb),
('72-6',72,6,'{"reference":{"ko":"누가복음 20장; 요한복음 12장","en":"Luke 20; John 12"},"provenance":"suggested_daily_distribution","sourcePage":123}'::jsonb),
('72-7',72,7,'{"reference":{"ko":"마태복음 21~23장; 마가복음 11장; 누가복음 19~20장; 요한복음 12장","en":"Matthew 21–23; Mark 11; Luke 19–20; John 12"},"provenance":"suggested_daily_distribution","sourcePage":123}'::jsonb),
('73-1',73,1,'{"reference":{"ko":"조셉 스미스—마태 1장","en":"Joseph Smith—Matthew 1"},"provenance":"suggested_daily_distribution","sourcePage":129}'::jsonb),
('73-2',73,2,'{"reference":{"ko":"마태복음 24장","en":"Matthew 24"},"provenance":"suggested_daily_distribution","sourcePage":129}'::jsonb),
('73-3',73,3,'{"reference":{"ko":"마태복음 25장","en":"Matthew 25"},"provenance":"suggested_daily_distribution","sourcePage":129}'::jsonb),
('73-4',73,4,'{"reference":{"ko":"마가복음 12장","en":"Mark 12"},"provenance":"suggested_daily_distribution","sourcePage":129}'::jsonb),
('73-5',73,5,'{"reference":{"ko":"마가복음 13장","en":"Mark 13"},"provenance":"suggested_daily_distribution","sourcePage":129}'::jsonb),
('73-6',73,6,'{"reference":{"ko":"누가복음 21장","en":"Luke 21"},"provenance":"suggested_daily_distribution","sourcePage":129}'::jsonb),
('73-7',73,7,'{"reference":{"ko":"조셉 스미스—마태 1장; 마태복음 24~25장; 마가복음 12~13장; 누가복음 21장","en":"Joseph Smith—Matthew 1; Matthew 24–25; Mark 12–13; Luke 21"},"provenance":"suggested_daily_distribution","sourcePage":129}'::jsonb),
('74-1',74,1,'{"reference":{"ko":"마태복음 26장","en":"Matthew 26"},"provenance":"suggested_daily_distribution","sourcePage":135}'::jsonb),
('74-2',74,2,'{"reference":{"ko":"마태복음 26장","en":"Matthew 26"},"provenance":"suggested_daily_distribution","sourcePage":135}'::jsonb),
('74-3',74,3,'{"reference":{"ko":"마가복음 14장","en":"Mark 14"},"provenance":"suggested_daily_distribution","sourcePage":135}'::jsonb),
('74-4',74,4,'{"reference":{"ko":"마가복음 14장","en":"Mark 14"},"provenance":"suggested_daily_distribution","sourcePage":135}'::jsonb),
('74-5',74,5,'{"reference":{"ko":"요한복음 13장","en":"John 13"},"provenance":"suggested_daily_distribution","sourcePage":135}'::jsonb),
('74-6',74,6,'{"reference":{"ko":"요한복음 13장","en":"John 13"},"provenance":"suggested_daily_distribution","sourcePage":135}'::jsonb),
('74-7',74,7,'{"reference":{"ko":"마태복음 26장; 마가복음 14장; 요한복음 13장","en":"Matthew 26; Mark 14; John 13"},"provenance":"suggested_daily_distribution","sourcePage":135}'::jsonb),
('75-1',75,1,'{"reference":{"ko":"요한복음 14장","en":"John 14"},"provenance":"suggested_daily_distribution","sourcePage":141}'::jsonb),
('75-2',75,2,'{"reference":{"ko":"요한복음 14장","en":"John 14"},"provenance":"suggested_daily_distribution","sourcePage":141}'::jsonb),
('75-3',75,3,'{"reference":{"ko":"요한복음 15장","en":"John 15"},"provenance":"suggested_daily_distribution","sourcePage":141}'::jsonb),
('75-4',75,4,'{"reference":{"ko":"요한복음 16장","en":"John 16"},"provenance":"suggested_daily_distribution","sourcePage":141}'::jsonb),
('75-5',75,5,'{"reference":{"ko":"요한복음 16장","en":"John 16"},"provenance":"suggested_daily_distribution","sourcePage":141}'::jsonb),
('75-6',75,6,'{"reference":{"ko":"요한복음 17장","en":"John 17"},"provenance":"suggested_daily_distribution","sourcePage":141}'::jsonb),
('75-7',75,7,'{"reference":{"ko":"요한복음 14~17장","en":"John 14–17"},"provenance":"suggested_daily_distribution","sourcePage":141}'::jsonb),
('76-1',76,1,'{"reference":{"ko":"누가복음 22장","en":"Luke 22"},"provenance":"suggested_daily_distribution","sourcePage":147}'::jsonb),
('76-2',76,2,'{"reference":{"ko":"누가복음 22장","en":"Luke 22"},"provenance":"suggested_daily_distribution","sourcePage":147}'::jsonb),
('76-3',76,3,'{"reference":{"ko":"누가복음 22장","en":"Luke 22"},"provenance":"suggested_daily_distribution","sourcePage":147}'::jsonb),
('76-4',76,4,'{"reference":{"ko":"요한복음 18장","en":"John 18"},"provenance":"suggested_daily_distribution","sourcePage":147}'::jsonb),
('76-5',76,5,'{"reference":{"ko":"요한복음 18장","en":"John 18"},"provenance":"suggested_daily_distribution","sourcePage":147}'::jsonb),
('76-6',76,6,'{"reference":{"ko":"요한복음 18장","en":"John 18"},"provenance":"suggested_daily_distribution","sourcePage":147}'::jsonb),
('76-7',76,7,'{"reference":{"ko":"누가복음 22장; 요한복음 18장","en":"Luke 22; John 18"},"provenance":"suggested_daily_distribution","sourcePage":147}'::jsonb),
('77-1',77,1,'{"reference":{"ko":"마태복음 27장","en":"Matthew 27"},"provenance":"suggested_daily_distribution","sourcePage":153}'::jsonb),
('77-2',77,2,'{"reference":{"ko":"마태복음 27장","en":"Matthew 27"},"provenance":"suggested_daily_distribution","sourcePage":153}'::jsonb),
('77-3',77,3,'{"reference":{"ko":"마가복음 15장","en":"Mark 15"},"provenance":"suggested_daily_distribution","sourcePage":153}'::jsonb),
('77-4',77,4,'{"reference":{"ko":"누가복음 23장","en":"Luke 23"},"provenance":"suggested_daily_distribution","sourcePage":153}'::jsonb),
('77-5',77,5,'{"reference":{"ko":"누가복음 23장","en":"Luke 23"},"provenance":"suggested_daily_distribution","sourcePage":153}'::jsonb),
('77-6',77,6,'{"reference":{"ko":"요한복음 19장","en":"John 19"},"provenance":"suggested_daily_distribution","sourcePage":153}'::jsonb),
('77-7',77,7,'{"reference":{"ko":"마태복음 27장; 마가복음 15장; 누가복음 23장; 요한복음 19장","en":"Matthew 27; Mark 15; Luke 23; John 19"},"provenance":"suggested_daily_distribution","sourcePage":153}'::jsonb),
('78-1',78,1,'{"reference":{"ko":"마태복음 28장","en":"Matthew 28"},"provenance":"suggested_daily_distribution","sourcePage":159}'::jsonb),
('78-2',78,2,'{"reference":{"ko":"마태복음 28장","en":"Matthew 28"},"provenance":"suggested_daily_distribution","sourcePage":159}'::jsonb),
('78-3',78,3,'{"reference":{"ko":"마가복음 16장","en":"Mark 16"},"provenance":"suggested_daily_distribution","sourcePage":159}'::jsonb),
('78-4',78,4,'{"reference":{"ko":"누가복음 24장","en":"Luke 24"},"provenance":"suggested_daily_distribution","sourcePage":159}'::jsonb),
('78-5',78,5,'{"reference":{"ko":"요한복음 20장","en":"John 20"},"provenance":"suggested_daily_distribution","sourcePage":159}'::jsonb),
('78-6',78,6,'{"reference":{"ko":"요한복음 21장","en":"John 21"},"provenance":"suggested_daily_distribution","sourcePage":159}'::jsonb),
('78-7',78,7,'{"reference":{"ko":"마태복음 28장; 마가복음 16장; 누가복음 24장; 요한복음 20~21장","en":"Matthew 28; Mark 16; Luke 24; John 20–21"},"provenance":"suggested_daily_distribution","sourcePage":159}'::jsonb),
('79-1',79,1,'{"reference":{"ko":"사도행전 1장","en":"Acts 1"},"provenance":"suggested_daily_distribution","sourcePage":165}'::jsonb),
('79-2',79,2,'{"reference":{"ko":"사도행전 1장","en":"Acts 1"},"provenance":"suggested_daily_distribution","sourcePage":165}'::jsonb),
('79-3',79,3,'{"reference":{"ko":"사도행전 2장","en":"Acts 2"},"provenance":"suggested_daily_distribution","sourcePage":165}'::jsonb),
('79-4',79,4,'{"reference":{"ko":"사도행전 3장","en":"Acts 3"},"provenance":"suggested_daily_distribution","sourcePage":165}'::jsonb),
('79-5',79,5,'{"reference":{"ko":"사도행전 4장","en":"Acts 4"},"provenance":"suggested_daily_distribution","sourcePage":165}'::jsonb),
('79-6',79,6,'{"reference":{"ko":"사도행전 5장","en":"Acts 5"},"provenance":"suggested_daily_distribution","sourcePage":165}'::jsonb),
('79-7',79,7,'{"reference":{"ko":"사도행전 1~5장","en":"Acts 1–5"},"provenance":"suggested_daily_distribution","sourcePage":165}'::jsonb),
('80-1',80,1,'{"reference":{"ko":"사도행전 6장","en":"Acts 6"},"provenance":"suggested_daily_distribution","sourcePage":171}'::jsonb),
('80-2',80,2,'{"reference":{"ko":"사도행전 6장","en":"Acts 6"},"provenance":"suggested_daily_distribution","sourcePage":171}'::jsonb),
('80-3',80,3,'{"reference":{"ko":"사도행전 7장","en":"Acts 7"},"provenance":"suggested_daily_distribution","sourcePage":171}'::jsonb),
('80-4',80,4,'{"reference":{"ko":"사도행전 8장","en":"Acts 8"},"provenance":"suggested_daily_distribution","sourcePage":171}'::jsonb),
('80-5',80,5,'{"reference":{"ko":"사도행전 8장","en":"Acts 8"},"provenance":"suggested_daily_distribution","sourcePage":171}'::jsonb),
('80-6',80,6,'{"reference":{"ko":"사도행전 9장","en":"Acts 9"},"provenance":"suggested_daily_distribution","sourcePage":171}'::jsonb),
('80-7',80,7,'{"reference":{"ko":"사도행전 6~9장","en":"Acts 6–9"},"provenance":"suggested_daily_distribution","sourcePage":171}'::jsonb),
('81-1',81,1,'{"reference":{"ko":"사도행전 10장","en":"Acts 10"},"provenance":"suggested_daily_distribution","sourcePage":177}'::jsonb),
('81-2',81,2,'{"reference":{"ko":"사도행전 11장","en":"Acts 11"},"provenance":"suggested_daily_distribution","sourcePage":177}'::jsonb),
('81-3',81,3,'{"reference":{"ko":"사도행전 12장","en":"Acts 12"},"provenance":"suggested_daily_distribution","sourcePage":177}'::jsonb),
('81-4',81,4,'{"reference":{"ko":"사도행전 13장","en":"Acts 13"},"provenance":"suggested_daily_distribution","sourcePage":177}'::jsonb),
('81-5',81,5,'{"reference":{"ko":"사도행전 14장","en":"Acts 14"},"provenance":"suggested_daily_distribution","sourcePage":177}'::jsonb),
('81-6',81,6,'{"reference":{"ko":"사도행전 15장","en":"Acts 15"},"provenance":"suggested_daily_distribution","sourcePage":177}'::jsonb),
('81-7',81,7,'{"reference":{"ko":"사도행전 10~15장","en":"Acts 10–15"},"provenance":"suggested_daily_distribution","sourcePage":177}'::jsonb),
('82-1',82,1,'{"reference":{"ko":"사도행전 16장","en":"Acts 16"},"provenance":"suggested_daily_distribution","sourcePage":183}'::jsonb),
('82-2',82,2,'{"reference":{"ko":"사도행전 17장","en":"Acts 17"},"provenance":"suggested_daily_distribution","sourcePage":183}'::jsonb),
('82-3',82,3,'{"reference":{"ko":"사도행전 18장","en":"Acts 18"},"provenance":"suggested_daily_distribution","sourcePage":183}'::jsonb),
('82-4',82,4,'{"reference":{"ko":"사도행전 19장","en":"Acts 19"},"provenance":"suggested_daily_distribution","sourcePage":183}'::jsonb),
('82-5',82,5,'{"reference":{"ko":"사도행전 20장","en":"Acts 20"},"provenance":"suggested_daily_distribution","sourcePage":183}'::jsonb),
('82-6',82,6,'{"reference":{"ko":"사도행전 21장","en":"Acts 21"},"provenance":"suggested_daily_distribution","sourcePage":183}'::jsonb),
('82-7',82,7,'{"reference":{"ko":"사도행전 16~21장","en":"Acts 16–21"},"provenance":"suggested_daily_distribution","sourcePage":183}'::jsonb),
('83-1',83,1,'{"reference":{"ko":"사도행전 22장","en":"Acts 22"},"provenance":"suggested_daily_distribution","sourcePage":189}'::jsonb),
('83-2',83,2,'{"reference":{"ko":"사도행전 23장","en":"Acts 23"},"provenance":"suggested_daily_distribution","sourcePage":189}'::jsonb),
('83-3',83,3,'{"reference":{"ko":"사도행전 24장","en":"Acts 24"},"provenance":"suggested_daily_distribution","sourcePage":189}'::jsonb),
('83-4',83,4,'{"reference":{"ko":"사도행전 25장","en":"Acts 25"},"provenance":"suggested_daily_distribution","sourcePage":189}'::jsonb),
('83-5',83,5,'{"reference":{"ko":"사도행전 26장","en":"Acts 26"},"provenance":"suggested_daily_distribution","sourcePage":189}'::jsonb),
('83-6',83,6,'{"reference":{"ko":"사도행전 27장; 사도행전 28장","en":"Acts 27; Acts 28"},"provenance":"suggested_daily_distribution","sourcePage":189}'::jsonb),
('83-7',83,7,'{"reference":{"ko":"사도행전 22~28장","en":"Acts 22–28"},"provenance":"suggested_daily_distribution","sourcePage":189}'::jsonb),
('84-1',84,1,'{"reference":{"ko":"로마서 1장","en":"Romans 1"},"provenance":"suggested_daily_distribution","sourcePage":197}'::jsonb),
('84-2',84,2,'{"reference":{"ko":"로마서 2장","en":"Romans 2"},"provenance":"suggested_daily_distribution","sourcePage":197}'::jsonb),
('84-3',84,3,'{"reference":{"ko":"로마서 3장","en":"Romans 3"},"provenance":"suggested_daily_distribution","sourcePage":197}'::jsonb),
('84-4',84,4,'{"reference":{"ko":"로마서 4장","en":"Romans 4"},"provenance":"suggested_daily_distribution","sourcePage":197}'::jsonb),
('84-5',84,5,'{"reference":{"ko":"로마서 5장","en":"Romans 5"},"provenance":"suggested_daily_distribution","sourcePage":197}'::jsonb),
('84-6',84,6,'{"reference":{"ko":"로마서 6장","en":"Romans 6"},"provenance":"suggested_daily_distribution","sourcePage":197}'::jsonb),
('84-7',84,7,'{"reference":{"ko":"로마서 1~6장","en":"Romans 1–6"},"provenance":"suggested_daily_distribution","sourcePage":197}'::jsonb),
('85-1',85,1,'{"reference":{"ko":"로마서 7장","en":"Romans 7"},"provenance":"suggested_daily_distribution","sourcePage":203}'::jsonb),
('85-2',85,2,'{"reference":{"ko":"로마서 8장; 로마서 9장","en":"Romans 8; Romans 9"},"provenance":"suggested_daily_distribution","sourcePage":203}'::jsonb),
('85-3',85,3,'{"reference":{"ko":"로마서 10장; 로마서 11장","en":"Romans 10; Romans 11"},"provenance":"suggested_daily_distribution","sourcePage":203}'::jsonb),
('85-4',85,4,'{"reference":{"ko":"로마서 12장","en":"Romans 12"},"provenance":"suggested_daily_distribution","sourcePage":203}'::jsonb),
('85-5',85,5,'{"reference":{"ko":"로마서 13장; 로마서 14장","en":"Romans 13; Romans 14"},"provenance":"suggested_daily_distribution","sourcePage":203}'::jsonb),
('85-6',85,6,'{"reference":{"ko":"로마서 15장; 로마서 16장","en":"Romans 15; Romans 16"},"provenance":"suggested_daily_distribution","sourcePage":203}'::jsonb),
('85-7',85,7,'{"reference":{"ko":"로마서 7~16장","en":"Romans 7–16"},"provenance":"suggested_daily_distribution","sourcePage":203}'::jsonb),
('86-1',86,1,'{"reference":{"ko":"고린도전서 1장","en":"1 Corinthians 1"},"provenance":"suggested_daily_distribution","sourcePage":209}'::jsonb),
('86-2',86,2,'{"reference":{"ko":"고린도전서 2장","en":"1 Corinthians 2"},"provenance":"suggested_daily_distribution","sourcePage":209}'::jsonb),
('86-3',86,3,'{"reference":{"ko":"고린도전서 3장","en":"1 Corinthians 3"},"provenance":"suggested_daily_distribution","sourcePage":209}'::jsonb),
('86-4',86,4,'{"reference":{"ko":"고린도전서 4장","en":"1 Corinthians 4"},"provenance":"suggested_daily_distribution","sourcePage":209}'::jsonb),
('86-5',86,5,'{"reference":{"ko":"고린도전서 5장","en":"1 Corinthians 5"},"provenance":"suggested_daily_distribution","sourcePage":209}'::jsonb),
('86-6',86,6,'{"reference":{"ko":"고린도전서 6장; 고린도전서 7장","en":"1 Corinthians 6; 1 Corinthians 7"},"provenance":"suggested_daily_distribution","sourcePage":209}'::jsonb),
('86-7',86,7,'{"reference":{"ko":"고린도전서 1~7장","en":"1 Corinthians 1–7"},"provenance":"suggested_daily_distribution","sourcePage":209}'::jsonb),
('87-1',87,1,'{"reference":{"ko":"고린도전서 8장","en":"1 Corinthians 8"},"provenance":"suggested_daily_distribution","sourcePage":215}'::jsonb),
('87-2',87,2,'{"reference":{"ko":"고린도전서 9장","en":"1 Corinthians 9"},"provenance":"suggested_daily_distribution","sourcePage":215}'::jsonb),
('87-3',87,3,'{"reference":{"ko":"고린도전서 10장","en":"1 Corinthians 10"},"provenance":"suggested_daily_distribution","sourcePage":215}'::jsonb),
('87-4',87,4,'{"reference":{"ko":"고린도전서 11장","en":"1 Corinthians 11"},"provenance":"suggested_daily_distribution","sourcePage":215}'::jsonb),
('87-5',87,5,'{"reference":{"ko":"고린도전서 12장","en":"1 Corinthians 12"},"provenance":"suggested_daily_distribution","sourcePage":215}'::jsonb),
('87-6',87,6,'{"reference":{"ko":"고린도전서 13장","en":"1 Corinthians 13"},"provenance":"suggested_daily_distribution","sourcePage":215}'::jsonb),
('87-7',87,7,'{"reference":{"ko":"고린도전서 8~13장","en":"1 Corinthians 8–13"},"provenance":"suggested_daily_distribution","sourcePage":215}'::jsonb),
('88-1',88,1,'{"reference":{"ko":"고린도전서 14장","en":"1 Corinthians 14"},"provenance":"suggested_daily_distribution","sourcePage":221}'::jsonb),
('88-2',88,2,'{"reference":{"ko":"고린도전서 14장","en":"1 Corinthians 14"},"provenance":"suggested_daily_distribution","sourcePage":221}'::jsonb),
('88-3',88,3,'{"reference":{"ko":"고린도전서 15장","en":"1 Corinthians 15"},"provenance":"suggested_daily_distribution","sourcePage":221}'::jsonb),
('88-4',88,4,'{"reference":{"ko":"고린도전서 15장","en":"1 Corinthians 15"},"provenance":"suggested_daily_distribution","sourcePage":221}'::jsonb),
('88-5',88,5,'{"reference":{"ko":"고린도전서 16장","en":"1 Corinthians 16"},"provenance":"suggested_daily_distribution","sourcePage":221}'::jsonb),
('88-6',88,6,'{"reference":{"ko":"고린도전서 16장","en":"1 Corinthians 16"},"provenance":"suggested_daily_distribution","sourcePage":221}'::jsonb),
('88-7',88,7,'{"reference":{"ko":"고린도전서 14~16장","en":"1 Corinthians 14–16"},"provenance":"suggested_daily_distribution","sourcePage":221}'::jsonb),
('89-1',89,1,'{"reference":{"ko":"고린도후서 1장","en":"2 Corinthians 1"},"provenance":"suggested_daily_distribution","sourcePage":227}'::jsonb),
('89-2',89,2,'{"reference":{"ko":"고린도후서 2장","en":"2 Corinthians 2"},"provenance":"suggested_daily_distribution","sourcePage":227}'::jsonb),
('89-3',89,3,'{"reference":{"ko":"고린도후서 3장","en":"2 Corinthians 3"},"provenance":"suggested_daily_distribution","sourcePage":227}'::jsonb),
('89-4',89,4,'{"reference":{"ko":"고린도후서 4장","en":"2 Corinthians 4"},"provenance":"suggested_daily_distribution","sourcePage":227}'::jsonb),
('89-5',89,5,'{"reference":{"ko":"고린도후서 5장","en":"2 Corinthians 5"},"provenance":"suggested_daily_distribution","sourcePage":227}'::jsonb),
('89-6',89,6,'{"reference":{"ko":"고린도후서 6장; 고린도후서 7장","en":"2 Corinthians 6; 2 Corinthians 7"},"provenance":"suggested_daily_distribution","sourcePage":227}'::jsonb),
('89-7',89,7,'{"reference":{"ko":"고린도후서 1~7장","en":"2 Corinthians 1–7"},"provenance":"suggested_daily_distribution","sourcePage":227}'::jsonb),
('90-1',90,1,'{"reference":{"ko":"고린도후서 8장","en":"2 Corinthians 8"},"provenance":"suggested_daily_distribution","sourcePage":233}'::jsonb),
('90-2',90,2,'{"reference":{"ko":"고린도후서 9장","en":"2 Corinthians 9"},"provenance":"suggested_daily_distribution","sourcePage":233}'::jsonb),
('90-3',90,3,'{"reference":{"ko":"고린도후서 10장","en":"2 Corinthians 10"},"provenance":"suggested_daily_distribution","sourcePage":233}'::jsonb),
('90-4',90,4,'{"reference":{"ko":"고린도후서 11장","en":"2 Corinthians 11"},"provenance":"suggested_daily_distribution","sourcePage":233}'::jsonb),
('90-5',90,5,'{"reference":{"ko":"고린도후서 12장","en":"2 Corinthians 12"},"provenance":"suggested_daily_distribution","sourcePage":233}'::jsonb),
('90-6',90,6,'{"reference":{"ko":"고린도후서 13장","en":"2 Corinthians 13"},"provenance":"suggested_daily_distribution","sourcePage":233}'::jsonb),
('90-7',90,7,'{"reference":{"ko":"고린도후서 8~13장","en":"2 Corinthians 8–13"},"provenance":"suggested_daily_distribution","sourcePage":233}'::jsonb),
('91-1',91,1,'{"reference":{"ko":"갈라디아서 1장","en":"Galatians 1"},"provenance":"suggested_daily_distribution","sourcePage":239}'::jsonb),
('91-2',91,2,'{"reference":{"ko":"갈라디아서 2장","en":"Galatians 2"},"provenance":"suggested_daily_distribution","sourcePage":239}'::jsonb),
('91-3',91,3,'{"reference":{"ko":"갈라디아서 3장","en":"Galatians 3"},"provenance":"suggested_daily_distribution","sourcePage":239}'::jsonb),
('91-4',91,4,'{"reference":{"ko":"갈라디아서 4장","en":"Galatians 4"},"provenance":"suggested_daily_distribution","sourcePage":239}'::jsonb),
('91-5',91,5,'{"reference":{"ko":"갈라디아서 5장","en":"Galatians 5"},"provenance":"suggested_daily_distribution","sourcePage":239}'::jsonb),
('91-6',91,6,'{"reference":{"ko":"갈라디아서 6장","en":"Galatians 6"},"provenance":"suggested_daily_distribution","sourcePage":239}'::jsonb),
('91-7',91,7,'{"reference":{"ko":"갈라디아서","en":"Galatians"},"provenance":"suggested_daily_distribution","sourcePage":239}'::jsonb),
('92-1',92,1,'{"reference":{"ko":"에베소서 1장","en":"Ephesians 1"},"provenance":"suggested_daily_distribution","sourcePage":245}'::jsonb),
('92-2',92,2,'{"reference":{"ko":"에베소서 2장","en":"Ephesians 2"},"provenance":"suggested_daily_distribution","sourcePage":245}'::jsonb),
('92-3',92,3,'{"reference":{"ko":"에베소서 3장","en":"Ephesians 3"},"provenance":"suggested_daily_distribution","sourcePage":245}'::jsonb),
('92-4',92,4,'{"reference":{"ko":"에베소서 4장","en":"Ephesians 4"},"provenance":"suggested_daily_distribution","sourcePage":245}'::jsonb),
('92-5',92,5,'{"reference":{"ko":"에베소서 5장","en":"Ephesians 5"},"provenance":"suggested_daily_distribution","sourcePage":245}'::jsonb),
('92-6',92,6,'{"reference":{"ko":"에베소서 6장","en":"Ephesians 6"},"provenance":"suggested_daily_distribution","sourcePage":245}'::jsonb),
('92-7',92,7,'{"reference":{"ko":"에베소서","en":"Ephesians"},"provenance":"suggested_daily_distribution","sourcePage":245}'::jsonb),
('93-1',93,1,'{"reference":{"ko":"빌립보서 1장","en":"Philippians 1"},"provenance":"suggested_daily_distribution","sourcePage":251}'::jsonb),
('93-2',93,2,'{"reference":{"ko":"빌립보서 2장","en":"Philippians 2"},"provenance":"suggested_daily_distribution","sourcePage":251}'::jsonb),
('93-3',93,3,'{"reference":{"ko":"빌립보서 3장; 빌립보서 4장","en":"Philippians 3; Philippians 4"},"provenance":"suggested_daily_distribution","sourcePage":251}'::jsonb),
('93-4',93,4,'{"reference":{"ko":"골로새서 1장","en":"Colossians 1"},"provenance":"suggested_daily_distribution","sourcePage":251}'::jsonb),
('93-5',93,5,'{"reference":{"ko":"골로새서 2장","en":"Colossians 2"},"provenance":"suggested_daily_distribution","sourcePage":251}'::jsonb),
('93-6',93,6,'{"reference":{"ko":"골로새서 3장; 골로새서 4장","en":"Colossians 3; Colossians 4"},"provenance":"suggested_daily_distribution","sourcePage":251}'::jsonb),
('93-7',93,7,'{"reference":{"ko":"빌립보서; 골로새서","en":"Philippians; Colossians"},"provenance":"suggested_daily_distribution","sourcePage":251}'::jsonb),
('94-1',94,1,'{"reference":{"ko":"데살로니가전서 1장","en":"1 Thessalonians 1"},"provenance":"suggested_daily_distribution","sourcePage":257}'::jsonb),
('94-2',94,2,'{"reference":{"ko":"데살로니가전서 2장","en":"1 Thessalonians 2"},"provenance":"suggested_daily_distribution","sourcePage":257}'::jsonb),
('94-3',94,3,'{"reference":{"ko":"데살로니가전서 3장; 데살로니가전서 4장","en":"1 Thessalonians 3; 1 Thessalonians 4"},"provenance":"suggested_daily_distribution","sourcePage":257}'::jsonb),
('94-4',94,4,'{"reference":{"ko":"데살로니가전서 5장","en":"1 Thessalonians 5"},"provenance":"suggested_daily_distribution","sourcePage":257}'::jsonb),
('94-5',94,5,'{"reference":{"ko":"데살로니가후서 1장","en":"2 Thessalonians 1"},"provenance":"suggested_daily_distribution","sourcePage":257}'::jsonb),
('94-6',94,6,'{"reference":{"ko":"데살로니가후서 2장; 데살로니가후서 3장","en":"2 Thessalonians 2; 2 Thessalonians 3"},"provenance":"suggested_daily_distribution","sourcePage":257}'::jsonb),
('94-7',94,7,'{"reference":{"ko":"데살로니가전서; 데살로니가후서","en":"1 Thessalonians; 2 Thessalonians"},"provenance":"suggested_daily_distribution","sourcePage":257}'::jsonb),
('95-1',95,1,'{"reference":{"ko":"디모데전서 1장; 디모데전서 2장","en":"1 Timothy 1; 1 Timothy 2"},"provenance":"suggested_daily_distribution","sourcePage":263}'::jsonb),
('95-2',95,2,'{"reference":{"ko":"디모데전서 3장; 디모데전서 4장","en":"1 Timothy 3; 1 Timothy 4"},"provenance":"suggested_daily_distribution","sourcePage":263}'::jsonb),
('95-3',95,3,'{"reference":{"ko":"디모데전서 5장; 디모데전서 6장; 디모데후서 1장","en":"1 Timothy 5; 1 Timothy 6; 2 Timothy 1"},"provenance":"suggested_daily_distribution","sourcePage":263}'::jsonb),
('95-4',95,4,'{"reference":{"ko":"디모데후서 2장; 디모데후서 3장","en":"2 Timothy 2; 2 Timothy 3"},"provenance":"suggested_daily_distribution","sourcePage":263}'::jsonb),
('95-5',95,5,'{"reference":{"ko":"디모데후서 4장; 디도서 1장","en":"2 Timothy 4; Titus 1"},"provenance":"suggested_daily_distribution","sourcePage":263}'::jsonb),
('95-6',95,6,'{"reference":{"ko":"디도서 2장; 디도서 3장; 빌레몬서 1장","en":"Titus 2; Titus 3; Philemon 1"},"provenance":"suggested_daily_distribution","sourcePage":263}'::jsonb),
('95-7',95,7,'{"reference":{"ko":"디모데전서; 디모데후서; 디도서; 빌레몬서","en":"1 Timothy; 2 Timothy; Titus; Philemon"},"provenance":"suggested_daily_distribution","sourcePage":263}'::jsonb),
('96-1',96,1,'{"reference":{"ko":"히브리서 1장","en":"Hebrews 1"},"provenance":"suggested_daily_distribution","sourcePage":269}'::jsonb),
('96-2',96,2,'{"reference":{"ko":"히브리서 2장","en":"Hebrews 2"},"provenance":"suggested_daily_distribution","sourcePage":269}'::jsonb),
('96-3',96,3,'{"reference":{"ko":"히브리서 3장","en":"Hebrews 3"},"provenance":"suggested_daily_distribution","sourcePage":269}'::jsonb),
('96-4',96,4,'{"reference":{"ko":"히브리서 4장","en":"Hebrews 4"},"provenance":"suggested_daily_distribution","sourcePage":269}'::jsonb),
('96-5',96,5,'{"reference":{"ko":"히브리서 5장","en":"Hebrews 5"},"provenance":"suggested_daily_distribution","sourcePage":269}'::jsonb),
('96-6',96,6,'{"reference":{"ko":"히브리서 6장","en":"Hebrews 6"},"provenance":"suggested_daily_distribution","sourcePage":269}'::jsonb),
('96-7',96,7,'{"reference":{"ko":"히브리서 1~6장","en":"Hebrews 1–6"},"provenance":"suggested_daily_distribution","sourcePage":269}'::jsonb),
('97-1',97,1,'{"reference":{"ko":"히브리서 7장","en":"Hebrews 7"},"provenance":"suggested_daily_distribution","sourcePage":275}'::jsonb),
('97-2',97,2,'{"reference":{"ko":"히브리서 8장","en":"Hebrews 8"},"provenance":"suggested_daily_distribution","sourcePage":275}'::jsonb),
('97-3',97,3,'{"reference":{"ko":"히브리서 9장","en":"Hebrews 9"},"provenance":"suggested_daily_distribution","sourcePage":275}'::jsonb),
('97-4',97,4,'{"reference":{"ko":"히브리서 10장","en":"Hebrews 10"},"provenance":"suggested_daily_distribution","sourcePage":275}'::jsonb),
('97-5',97,5,'{"reference":{"ko":"히브리서 11장","en":"Hebrews 11"},"provenance":"suggested_daily_distribution","sourcePage":275}'::jsonb),
('97-6',97,6,'{"reference":{"ko":"히브리서 12장; 히브리서 13장","en":"Hebrews 12; Hebrews 13"},"provenance":"suggested_daily_distribution","sourcePage":275}'::jsonb),
('97-7',97,7,'{"reference":{"ko":"히브리서 7~13장","en":"Hebrews 7–13"},"provenance":"suggested_daily_distribution","sourcePage":275}'::jsonb),
('98-1',98,1,'{"reference":{"ko":"야고보서 1장","en":"James 1"},"provenance":"suggested_daily_distribution","sourcePage":281}'::jsonb),
('98-2',98,2,'{"reference":{"ko":"야고보서 1장","en":"James 1"},"provenance":"suggested_daily_distribution","sourcePage":281}'::jsonb),
('98-3',98,3,'{"reference":{"ko":"야고보서 2장","en":"James 2"},"provenance":"suggested_daily_distribution","sourcePage":281}'::jsonb),
('98-4',98,4,'{"reference":{"ko":"야고보서 3장","en":"James 3"},"provenance":"suggested_daily_distribution","sourcePage":281}'::jsonb),
('98-5',98,5,'{"reference":{"ko":"야고보서 4장","en":"James 4"},"provenance":"suggested_daily_distribution","sourcePage":281}'::jsonb),
('98-6',98,6,'{"reference":{"ko":"야고보서 5장","en":"James 5"},"provenance":"suggested_daily_distribution","sourcePage":281}'::jsonb),
('98-7',98,7,'{"reference":{"ko":"야고보서","en":"James"},"provenance":"suggested_daily_distribution","sourcePage":281}'::jsonb),
('99-1',99,1,'{"reference":{"ko":"베드로전서 1장","en":"1 Peter 1"},"provenance":"suggested_daily_distribution","sourcePage":287}'::jsonb),
('99-2',99,2,'{"reference":{"ko":"베드로전서 2장","en":"1 Peter 2"},"provenance":"suggested_daily_distribution","sourcePage":287}'::jsonb),
('99-3',99,3,'{"reference":{"ko":"베드로전서 3장; 베드로전서 4장","en":"1 Peter 3; 1 Peter 4"},"provenance":"suggested_daily_distribution","sourcePage":287}'::jsonb),
('99-4',99,4,'{"reference":{"ko":"베드로전서 5장","en":"1 Peter 5"},"provenance":"suggested_daily_distribution","sourcePage":287}'::jsonb),
('99-5',99,5,'{"reference":{"ko":"베드로후서 1장","en":"2 Peter 1"},"provenance":"suggested_daily_distribution","sourcePage":287}'::jsonb),
('99-6',99,6,'{"reference":{"ko":"베드로후서 2장; 베드로후서 3장","en":"2 Peter 2; 2 Peter 3"},"provenance":"suggested_daily_distribution","sourcePage":287}'::jsonb),
('99-7',99,7,'{"reference":{"ko":"베드로전서; 베드로후서","en":"1 Peter; 2 Peter"},"provenance":"suggested_daily_distribution","sourcePage":287}'::jsonb),
('100-1',100,1,'{"reference":{"ko":"요한일서 1장","en":"1 John 1"},"provenance":"suggested_daily_distribution","sourcePage":293}'::jsonb),
('100-2',100,2,'{"reference":{"ko":"요한일서 2장","en":"1 John 2"},"provenance":"suggested_daily_distribution","sourcePage":293}'::jsonb),
('100-3',100,3,'{"reference":{"ko":"요한일서 3장; 요한일서 4장","en":"1 John 3; 1 John 4"},"provenance":"suggested_daily_distribution","sourcePage":293}'::jsonb),
('100-4',100,4,'{"reference":{"ko":"요한일서 5장","en":"1 John 5"},"provenance":"suggested_daily_distribution","sourcePage":293}'::jsonb),
('100-5',100,5,'{"reference":{"ko":"요한이서 1장","en":"2 John 1"},"provenance":"suggested_daily_distribution","sourcePage":293}'::jsonb),
('100-6',100,6,'{"reference":{"ko":"요한삼서 1장; 유다서 1장","en":"3 John 1; Jude 1"},"provenance":"suggested_daily_distribution","sourcePage":293}'::jsonb),
('100-7',100,7,'{"reference":{"ko":"요한1서~요한3서; 유다서","en":"1 John; 2 John; 3 John; Jude"},"provenance":"suggested_daily_distribution","sourcePage":293}'::jsonb),
('101-1',101,1,'{"reference":{"ko":"요한계시록 1장","en":"Revelation 1"},"provenance":"suggested_daily_distribution","sourcePage":301}'::jsonb),
('101-2',101,2,'{"reference":{"ko":"요한계시록 1장","en":"Revelation 1"},"provenance":"suggested_daily_distribution","sourcePage":301}'::jsonb),
('101-3',101,3,'{"reference":{"ko":"요한계시록 2장","en":"Revelation 2"},"provenance":"suggested_daily_distribution","sourcePage":301}'::jsonb),
('101-4',101,4,'{"reference":{"ko":"요한계시록 3장","en":"Revelation 3"},"provenance":"suggested_daily_distribution","sourcePage":301}'::jsonb),
('101-5',101,5,'{"reference":{"ko":"요한계시록 4장","en":"Revelation 4"},"provenance":"suggested_daily_distribution","sourcePage":301}'::jsonb),
('101-6',101,6,'{"reference":{"ko":"요한계시록 5장","en":"Revelation 5"},"provenance":"suggested_daily_distribution","sourcePage":301}'::jsonb),
('101-7',101,7,'{"reference":{"ko":"요한계시록 1~5장","en":"Revelation 1–5"},"provenance":"suggested_daily_distribution","sourcePage":301}'::jsonb),
('102-1',102,1,'{"reference":{"ko":"요한계시록 6장","en":"Revelation 6"},"provenance":"suggested_daily_distribution","sourcePage":307}'::jsonb),
('102-2',102,2,'{"reference":{"ko":"요한계시록 7장; 요한계시록 8장","en":"Revelation 7; Revelation 8"},"provenance":"suggested_daily_distribution","sourcePage":307}'::jsonb),
('102-3',102,3,'{"reference":{"ko":"요한계시록 9장","en":"Revelation 9"},"provenance":"suggested_daily_distribution","sourcePage":307}'::jsonb),
('102-4',102,4,'{"reference":{"ko":"요한계시록 10장; 요한계시록 11장","en":"Revelation 10; Revelation 11"},"provenance":"suggested_daily_distribution","sourcePage":307}'::jsonb),
('102-5',102,5,'{"reference":{"ko":"요한계시록 12장","en":"Revelation 12"},"provenance":"suggested_daily_distribution","sourcePage":307}'::jsonb),
('102-6',102,6,'{"reference":{"ko":"요한계시록 13장; 요한계시록 14장","en":"Revelation 13; Revelation 14"},"provenance":"suggested_daily_distribution","sourcePage":307}'::jsonb),
('102-7',102,7,'{"reference":{"ko":"요한계시록 6~14장","en":"Revelation 6–14"},"provenance":"suggested_daily_distribution","sourcePage":307}'::jsonb),
('103-1',103,1,'{"reference":{"ko":"요한계시록 15장","en":"Revelation 15"},"provenance":"suggested_daily_distribution","sourcePage":313}'::jsonb),
('103-2',103,2,'{"reference":{"ko":"요한계시록 16장","en":"Revelation 16"},"provenance":"suggested_daily_distribution","sourcePage":313}'::jsonb),
('103-3',103,3,'{"reference":{"ko":"요한계시록 17장; 요한계시록 18장","en":"Revelation 17; Revelation 18"},"provenance":"suggested_daily_distribution","sourcePage":313}'::jsonb),
('103-4',103,4,'{"reference":{"ko":"요한계시록 19장","en":"Revelation 19"},"provenance":"suggested_daily_distribution","sourcePage":313}'::jsonb),
('103-5',103,5,'{"reference":{"ko":"요한계시록 20장","en":"Revelation 20"},"provenance":"suggested_daily_distribution","sourcePage":313}'::jsonb),
('103-6',103,6,'{"reference":{"ko":"요한계시록 21장; 요한계시록 22장","en":"Revelation 21; Revelation 22"},"provenance":"suggested_daily_distribution","sourcePage":313}'::jsonb),
('103-7',103,7,'{"reference":{"ko":"요한계시록 15~22장","en":"Revelation 15–22"},"provenance":"suggested_daily_distribution","sourcePage":313}'::jsonb),
('104-1',104,1,'{"reference":{"ko":"성탄절","en":"Christmas"},"provenance":"suggested_daily_distribution","sourcePage":319}'::jsonb),
('104-2',104,2,'{"reference":{"ko":"성탄절","en":"Christmas"},"provenance":"suggested_daily_distribution","sourcePage":319}'::jsonb),
('104-3',104,3,'{"reference":{"ko":"성탄절","en":"Christmas"},"provenance":"suggested_daily_distribution","sourcePage":319}'::jsonb),
('104-4',104,4,'{"reference":{"ko":"성탄절","en":"Christmas"},"provenance":"suggested_daily_distribution","sourcePage":319}'::jsonb),
('104-5',104,5,'{"reference":{"ko":"성탄절","en":"Christmas"},"provenance":"suggested_daily_distribution","sourcePage":319}'::jsonb),
('104-6',104,6,'{"reference":{"ko":"성탄절","en":"Christmas"},"provenance":"suggested_daily_distribution","sourcePage":319}'::jsonb),
('104-7',104,7,'{"reference":{"ko":"성탄절","en":"Christmas"},"provenance":"suggested_daily_distribution","sourcePage":319}'::jsonb)
) as v(id,week,day,data)
where exists(select 1 from ggc.weeks w where w.id=v.week)
on conflict do nothing;

select case
  when to_regclass('ggc.events') is not null
   and to_regclass('ggc.prompt_reply_reactions') is not null
   and to_regclass('ggc.verse_notes') is not null
   and to_regclass('ggc.text_note_comments') is not null
   and to_regclass('ggc.daily_insights') is not null
   and to_regclass('ggc.study_prompt_assignments') is not null
   and to_regclass('ggc.study_range_thoughts') is not null
   and to_regclass('ggc.study_material_progress') is not null
   and to_regclass('ggc.study_day_completion') is not null
   and to_regclass('ggc.study_point_events') is not null
   and (select count(*) from ggc.weeks where id between 53 and 104) = 52
   and to_regclass('ggc.stored_files') is not null
   and to_regclass('public.ggc_auth_user') is not null
   and to_regclass('public.ggc_auth_session') is not null
  then '완료: 와드 일정·함께 생각하기·의견 달기·로그인·파일 저장 표와 2027년 신약 52주가 준비되었습니다 (기존 기록 유지)'
  else '실패: 표를 만들지 못했습니다'
end as result;
