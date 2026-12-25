-- Atomic outbox claiming for private workers.
-- This function only leases work; it does not run inference or mark jobs complete.
-- Apply through the authorized Supabase migration workflow.

create or replace function public.claim_ai_video_outbox(
  p_worker_id text,
  p_batch_size integer default 1,
  p_lease_seconds integer default 300
)
returns setof public.ai_video_job_outbox
language plpgsql
security definer
set search_path = ''
as $$
begin
  if coalesce(current_setting('request.jwt.claim.role', true), '') <> 'service_role' then
    raise exception 'service_role_required' using errcode = '42501';
  end if;

  if p_worker_id is null or length(trim(p_worker_id)) = 0 or length(p_worker_id) > 120 then
    raise exception 'invalid_worker_id' using errcode = '22023';
  end if;
  if p_batch_size < 1 or p_batch_size > 20 then
    raise exception 'invalid_batch_size' using errcode = '22023';
  end if;
  if p_lease_seconds < 30 or p_lease_seconds > 3600 then
    raise exception 'invalid_lease_seconds' using errcode = '22023';
  end if;

  return query
  with candidates as (
    select o.id
    from public.ai_video_job_outbox as o
    where o.processed_at is null
      and o.dead_lettered_at is null
      and o.available_at <= now()
      and (o.locked_at is null or o.locked_at < now() - make_interval(secs => p_lease_seconds))
    order by o.available_at asc, o.created_at asc
    for update skip locked
    limit p_batch_size
  )
  update public.ai_video_job_outbox as o
  set locked_at = now(),
      locked_by = p_worker_id,
      attempts = o.attempts + 1
  from candidates as c
  where o.id = c.id
  returning o.*;
end;
$$;

revoke all on function public.claim_ai_video_outbox(text, integer, integer) from public, anon, authenticated;
grant execute on function public.claim_ai_video_outbox(text, integer, integer) to service_role;
