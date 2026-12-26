-- Atomically enqueue every newly submitted AI video job.
-- The trigger runs in the same transaction as the job insert, so a job
-- cannot be committed without its corresponding generate_video outbox event.
-- Apply through the authorized Supabase migration workflow; a GitHub commit
-- does not change the live database.

create or replace function public.enqueue_ai_video_job()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  insert into public.ai_video_job_outbox (job_id, event_type, payload)
  values (new.id, 'generate_video', '{}'::jsonb)
  on conflict (job_id, event_type) do nothing;

  return new;
end;
$$;

revoke all on function public.enqueue_ai_video_job() from public, anon, authenticated;

drop trigger if exists ai_video_jobs_enqueue_outbox on public.ai_video_jobs;
create trigger ai_video_jobs_enqueue_outbox
after insert on public.ai_video_jobs
for each row
execute function public.enqueue_ai_video_job();

comment on function public.enqueue_ai_video_job() is
  'Creates the durable generate_video outbox event in the same transaction as each AI video job insert.';
