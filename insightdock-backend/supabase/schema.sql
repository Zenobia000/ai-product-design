-- InsightDock 2.0 資料表草稿（給「資料庫」組員參考，待組內確認）
-- 在 Supabase 的 SQL Editor 執行。延伸 1.0 的資料表時，請對照現有欄位調整。

-- 專案成員與角色：同一個人在不同專案可以是不同角色
create table if not exists project_members (
  project_id uuid not null,
  user_id    uuid not null references auth.users(id) on delete cascade,
  role       text not null check (role in ('researcher', 'team', 'client')),
  primary key (project_id, user_id)
);

create table if not exists interviews (
  id                uuid primary key default gen_random_uuid(),
  project_id        uuid not null,
  title             text not null,
  outline           text[] not null default '{}',
  participant_names text[] not null default '{}',   -- 同意書姓名，只有研究員看得到
  recording_path    text,                           -- Supabase Storage 路徑
  status            text not null default 'created',
  created_at        timestamptz not null default now(),
  expires_at        timestamptz not null default now() + interval '90 days'
);

create table if not exists segments (
  id            text primary key,
  interview_id  uuid not null references interviews(id) on delete cascade,
  start_sec     real not null,
  end_sec       real not null,
  speaker       text not null,
  text_raw      text not null,       -- 原文：只有研究員能讀
  text_redacted text not null,       -- 遮蔽後：團隊可讀
  pii           jsonb not null default '[]'
);

create table if not exists findings (
  id           text primary key,
  interview_id uuid not null references interviews(id) on delete cascade,
  kind         text not null check (kind in ('summary', 'topic')),
  text         text not null,
  topic        text,
  segment_ids  text[] not null,
  status       text not null default 'pending' check (status in ('pending','accepted','edited','rejected')),
  reviewed_by  uuid references auth.users(id),
  reviewed_at  timestamptz
);

create table if not exists jobs (
  id           text primary key,
  interview_id uuid not null references interviews(id) on delete cascade,
  status       text not null default 'queued',
  step         text,
  error        text,
  updated_at   timestamptz not null default now()
);

-- ---------- RLS：依角色給資料 ----------
alter table interviews enable row level security;
alter table segments   enable row level security;
alter table findings   enable row level security;
alter table jobs       enable row level security;

create or replace function my_role(p_project uuid) returns text
language sql stable security definer as $$
  select role from project_members where project_id = p_project and user_id = auth.uid()
$$;

-- 訪談：專案成員都看得到基本資料
create policy "members read interviews" on interviews for select
  using (my_role(project_id) is not null);

-- 逐字稿：研究員、團隊可讀，客戶不行
-- 注意：RLS 只能擋「整列」，擋不了 text_raw 這個欄位。
-- 做法一：團隊與客戶一律透過後端 API 讀（後端依角色決定給哪個欄位）
-- 做法二：另外建一個只有 text_redacted 的 view 給團隊讀
create policy "researcher and team read segments" on segments for select
  using (exists (select 1 from interviews i where i.id = interview_id
                 and my_role(i.project_id) in ('researcher', 'team')));

-- 分析結果：研究員、團隊看全部；客戶只看確認過的
create policy "read findings by role" on findings for select
  using (exists (select 1 from interviews i where i.id = interview_id and (
           my_role(i.project_id) in ('researcher', 'team')
           or (my_role(i.project_id) = 'client' and status in ('accepted', 'edited')))));

-- 只有研究員能確認、修改、駁回
create policy "researcher reviews findings" on findings for update
  using (exists (select 1 from interviews i where i.id = interview_id
                 and my_role(i.project_id) = 'researcher'));

-- 後端用 service_role key 寫入 segments、findings、jobs，不受 RLS 限制

-- 處理進度：開啟 Realtime，前端可即時收到 jobs 狀態變化
alter publication supabase_realtime add table jobs;

-- ---------- 保存期限：每天凌晨 3 點刪除到期訪談（需要啟用 pg_cron）----------
-- 錄影檔在 Storage 裡，要另外刪（後端的 /api/admin/retention/run 或 Edge Function）
-- select cron.schedule('retention', '0 3 * * *', $$ delete from interviews where expires_at < now() $$);
