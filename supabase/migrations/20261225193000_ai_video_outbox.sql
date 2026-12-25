-- Durable transactional outbox for first-party AI video generation.
-- Apply only through the authorized Supabase migration workflow.
-- A GitHub commit does not apply this migration to the live database.

alter table public.ai_video_jobs
  add column if not exists idempotency_key uuid;

create unique index if not exists ai_video_jobs_user_idempotency_uidx
  on public.ai_video_jobs (user_id, idempotency_key)
  where idempotency_key is not null;

create table if not exists public.ai_video_job_outbox (
  id uuid primary key default gen_random_uuid(),
  job_id uuid not null references public.ai_video_jobs(id) on delete cascade,
  event_type text not null default 'generate_video'
    check (event_type = 'generate_video'),
  payload jsonb not null default '{}'::jsonb,
  available_at timestamptz not null default now(),
  attempts integer not null default 0 check (attempts >= 0),
  locked_at timestamptz,
  locked_by text,
  processed_at timestamptz,
  dead_lettered_at timestamptz,
  last_error text,
  created_at timestamptz not null default now(),
  constraint ai_video_job_outbox_one_event_per_job unique (job_id, event_type),
  constraint ai_video_job_outbox_lock_pair check (
    (locked_at is null) = (locked_by is null)
  ),
  constraint ai_video_job_outbox_terminal_exclusive check (
    not (processed_at is not null and dead_lettered_at is not null)
  )
);

create index if not exists ai_video_job_outbox_ready_idx
  on public.ai_video_job_outbox (available_at, created_at)
  where processed_at is null and dead_lettered_at is null;

create index if not exists ai_video_job_outbox_expired_lease_idx
  on public.ai_video_job_outbox (locked_at)
  where locked_at is not null and processed_at is null and dead_lettered_at is null;

alter table public.ai_video_job_outbox enable row level security;

-- The outbox is internal infrastructure: no browser role receives access.
revoke all on public.ai_video_job_outbox from anon, authenticated;
grant all on public.ai_video_job_outbox to service_role;

-- The backend should insert the job and its outbox event in one database
-- transaction. Workers claim rows with FOR UPDATE SKIP LOCKED, set a lease
-- (locked_at/locked_by), and commit before doing GPU work. Expired leases can
-- be reclaimed. Processing must be idempotent; failures use backoff via
-- available_at and eventually set dead_lettered_at.
