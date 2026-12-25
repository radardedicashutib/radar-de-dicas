-- Durable job registry for the first-party AI video worker.
-- Review and apply through the project's Supabase migration workflow.
-- This file is not applied to the live Supabase project by a GitHub commit.

create table if not exists public.ai_video_jobs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  status text not null default 'queued'
    check (status in ('queued', 'preparing', 'generating', 'compositing', 'completed', 'failed', 'cancelled')),
  progress smallint not null default 0 check (progress between 0 and 100),
  format text not null default '9:16' check (format = '9:16'),
  style text not null check (style in ('UGC', 'POV', 'Review', 'Unboxing', 'Viral', 'Ads', 'Vendas', 'Apresentador')),
  scene_count smallint not null check (scene_count between 1 and 8),
  input_payload jsonb not null,
  result_storage_path text,
  error_code text,
  message text not null default 'Na fila, aguardando processamento.',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  started_at timestamptz,
  finished_at timestamptz,
  constraint ai_video_jobs_completed_progress check (status <> 'completed' or progress = 100),
  constraint ai_video_jobs_finished_state check (
    (status in ('completed', 'failed', 'cancelled')) = (finished_at is not null)
  )
);

create index if not exists ai_video_jobs_user_created_idx
  on public.ai_video_jobs (user_id, created_at desc);

create index if not exists ai_video_jobs_status_created_idx
  on public.ai_video_jobs (status, created_at)
  where status in ('queued', 'preparing', 'generating', 'compositing');

create or replace function public.ai_video_jobs_set_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists ai_video_jobs_updated_at on public.ai_video_jobs;
create trigger ai_video_jobs_updated_at
before update on public.ai_video_jobs
for each row execute function public.ai_video_jobs_set_updated_at();

alter table public.ai_video_jobs enable row level security;

drop policy if exists "Users can read their own AI video jobs" on public.ai_video_jobs;
create policy "Users can read their own AI video jobs"
on public.ai_video_jobs
for select
to authenticated
using (auth.uid() = user_id);

drop policy if exists "Users can submit their own AI video jobs" on public.ai_video_jobs;
create policy "Users can submit their own AI video jobs"
on public.ai_video_jobs
for insert
to authenticated
with check (
  auth.uid() = user_id
  and status = 'queued'
  and progress = 0
  and result_storage_path is null
  and error_code is null
  and started_at is null
  and finished_at is null
);

-- Deliberately no authenticated UPDATE or DELETE policy.
-- Only the trusted backend/worker using the service role may advance jobs,
-- store results, or mark failures/cancellations. Never expose service-role keys.
revoke all on public.ai_video_jobs from anon;
grant select, insert on public.ai_video_jobs to authenticated;
