-- Private bucket for generated MP4 files.
-- Apply through the authorized Supabase migration workflow.
-- No public read policy is created; browser access must use short-lived signed URLs.

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'ai-video-results',
  'ai-video-results',
  false,
  209715200,
  array['video/mp4']::text[]
)
on conflict (id) do update
set name = excluded.name,
    public = false,
    file_size_limit = excluded.file_size_limit,
    allowed_mime_types = excluded.allowed_mime_types;

-- Intentionally do not create anon/authenticated policies on storage.objects.
-- The trusted backend/worker uses service_role for upload and creates a
-- short-lived signed URL only after checking the job's user_id.
