-- Worker lease completion and retry/dead-letter helpers.
-- These functions manage queue bookkeeping only; they do not run video inference.
-- Apply through the authorized Supabase migration workflow.

create or replace function public.ack_ai_video_outbox(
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
  if p_worker_id is null or length(trim(p_worker_id)) = 0 then
    raise exception 'invalid_worker_id' using errcode = '22023';
  end if;

  update public.ai_video_job_outbox
  set processed_at = now(),
      locked_at = null,
      locked_by = null,
      last_error = null
  where id = p_event_id
    and locked_by = p_worker_id
    and processed_at is null
    and dead_lettered_at is null;
  get diagnostics v_updated = row_count;
  return v_updated = 1;
end;
$$;

create or replace function public.retry_ai_video_outbox(
  p_event_id uuid,
  p_worker_id text,
  p_error text,
  p_max_attempts integer default 5,
  p_backoff_seconds integer default 60
)
returns text
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_event public.ai_video_job_outbox%rowtype;
begin
  if coalesce(current_setting('request.jwt.claim.role', true), '') <> 'service_role' then
    raise exception 'service_role_required' using errcode = '42501';
  end if;
  if p_worker_id is null or length(trim(p_worker_id)) = 0 then
    raise exception 'invalid_worker_id' using errcode = '22023';
  end if;
  if p_max_attempts < 1 or p_max_attempts > 20 then
    raise exception 'invalid_max_attempts' using errcode = '22023';
  end if;
  if p_backoff_seconds < 1 or p_backoff_seconds > 86400 then
    raise exception 'invalid_backoff_seconds' using errcode = '22023';
  end if;

  select *
  into v_event
  from public.ai_video_job_outbox
  where id = p_event_id
    and locked_by = p_worker_id
    and processed_at is null
    and dead_lettered_at is null
  for update;

  if not found then
    return 'lease_not_owned';
  end if;

  if v_event.attempts >= p_max_attempts then
    update public.ai_video_job_outbox
    set dead_lettered_at = now(),
        locked_at = null,
        locked_by = null,
        last_error = left(coalesce(p_error, 'Falha sem detalhe.'), 1000)
    where id = p_event_id;

    update public.ai_video_jobs
    set status = 'failed',
        progress = least(progress, 99),
        error_code = 'worker_retries_exhausted',
        message = 'Não foi possível concluir a geração após várias tentativas.',
        finished_at = now()
    where id = v_event.job_id
      and status in ('queued', 'preparing', 'generating', 'compositing');

    return 'dead_lettered';
  end if;

  update public.ai_video_job_outbox
  set available_at = now() + make_interval(secs => p_backoff_seconds),
      locked_at = null,
      locked_by = null,
      last_error = left(coalesce(p_error, 'Falha sem detalhe.'), 1000)
  where id = p_event_id;

  return 'scheduled_retry';
end;
$$;

revoke all on function public.ack_ai_video_outbox(uuid, text) from public, anon, authenticated;
revoke all on function public.retry_ai_video_outbox(uuid, text, text, integer, integer) from public, anon, authenticated;
grant execute on function public.ack_ai_video_outbox(uuid, text) to service_role;
grant execute on function public.retry_ai_video_outbox(uuid, text, text, integer, integer) to service_role;
