-- Keep long-running local video inference jobs leased while a worker is active.
-- Apply with the project's authorized Supabase migration workflow.

create or replace function public.renew_ai_video_outbox_lease(
  p_event_id uuid,
  p_worker_id text
)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_updated integer;
begin
  if coalesce(current_setting('request.jwt.claim.role', true), '') <> 'service_role' then
    raise exception 'service_role_required' using errcode = '42501';
  end if;
  if p_worker_id is null or length(trim(p_worker_id)) = 0 or length(p_worker_id) > 120 then
    raise exception 'invalid_worker_id' using errcode = '22023';
  end if;

  update public.ai_video_job_outbox
  set locked_at = now()
  where id = p_event_id
    and locked_by = p_worker_id
    and processed_at is null
    and dead_lettered_at is null;

  get diagnostics v_updated = row_count;
  return v_updated = 1;
end;
$$;

revoke all on function public.renew_ai_video_outbox_lease(uuid, text) from public, anon, authenticated;
grant execute on function public.renew_ai_video_outbox_lease(uuid, text) to service_role;
