-- Additive schema draft for model sessions and report drafts.
-- Review against the live Supabase schema before applying.

create table if not exists ai_model_sessions (
  id           text primary key,
  project_id   uuid not null,
  interview_id uuid references interviews(id) on delete cascade,
  model_kind   text not null check (model_kind in ('respondent', 'interviewer')),
  title        text not null,
  -- Store only redacted/synthetic persona configuration. Never store provider keys.
  config       jsonb not null default '{}'::jsonb,
  status       text not null default 'active' check (status in ('active', 'closed')),
  closed_at    timestamptz,  -- closed sessions stay readable; no new turns
  created_by   uuid references auth.users(id) on delete set null,
  created_at   timestamptz not null default now(),
  expires_at   timestamptz not null default now() + interval '90 days'
);

create table if not exists ai_model_messages (
  id          text primary key,
  session_id  text not null references ai_model_sessions(id) on delete cascade,
  role        text not null check (role in ('user', 'assistant')),
  content     text not null, -- Sanitized text only; redact before insert.
  generator   text check (generator in ('llm', 'rule')),  -- null for user messages
  created_at  timestamptz not null default now()
);

create table if not exists report_drafts (
  id                  text primary key,
  interview_id        uuid not null references interviews(id) on delete cascade,
  status              text not null default 'draft'
                        check (status in ('draft', 'approved', 'rejected')),
  title               text not null,
  executive_summary   text not null,
  sections            jsonb not null default '[]'::jsonb,  -- each: heading, text, source_segment_ids, source_finding_ids
  source_segment_ids  text[] not null default '{}',
  generator           text not null default 'rule' check (generator in ('llm', 'rule')),
  warnings            text[] not null default '{}',
  created_by          uuid references auth.users(id) on delete set null,
  reviewed_by         uuid references auth.users(id) on delete set null,
  created_at          timestamptz not null default now(),
  updated_at          timestamptz,
  reviewed_at         timestamptz
);

create index if not exists ai_model_sessions_project_idx
  on ai_model_sessions(project_id, created_at desc);
create index if not exists ai_model_messages_session_idx
  on ai_model_messages(session_id, created_at);
create index if not exists report_drafts_interview_idx
  on report_drafts(interview_id, created_at desc);

alter table ai_model_sessions enable row level security;
alter table ai_model_messages enable row level security;
alter table report_drafts enable row level security;

-- Session membership is checked using the owning project. The backend must
-- set project_id only after verifying access to the selected interview/project.
create policy "project members read model sessions" on ai_model_sessions for select
  using (my_role(project_id) in ('researcher', 'team') and created_by = auth.uid());
create policy "researchers and team create model sessions" on ai_model_sessions for insert
  with check (my_role(project_id) in ('researcher', 'team'));
create policy "project members read model messages" on ai_model_messages for select
  using (exists (select 1 from ai_model_sessions s
                 where s.id = session_id and my_role(s.project_id) in ('researcher', 'team')
                   and s.created_by = auth.uid()));

-- Treat synthetic/working sessions as internal; client role has no policy.
create policy "researchers and team write model messages" on ai_model_messages for insert
  with check (exists (select 1 from ai_model_sessions s
                      where s.id = session_id and my_role(s.project_id) in ('researcher', 'team')
                        and s.created_by = auth.uid()));

create policy "researchers read own report drafts" on report_drafts for select
  using (exists (select 1 from interviews i where i.id = interview_id
                 and my_role(i.project_id) = 'researcher'
                 and created_by = auth.uid()));
create policy "researchers create report drafts" on report_drafts for insert
  with check (exists (select 1 from interviews i where i.id = interview_id
                      and my_role(i.project_id) = 'researcher'));
create policy "researchers review report drafts" on report_drafts for update
  using (exists (select 1 from interviews i where i.id = interview_id
                 and my_role(i.project_id) = 'researcher'))
  with check (exists (select 1 from interviews i where i.id = interview_id
                      and my_role(i.project_id) = 'researcher'));

-- Include these tables in a scheduled retention/deletion job using expires_at
-- for sessions and interviews.expires_at for report drafts. Do not expose
-- session drafts or raw prompts through the public client-report API.
