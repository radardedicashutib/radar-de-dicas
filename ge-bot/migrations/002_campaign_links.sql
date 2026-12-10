-- Draft: review paid entitlement and deploy only after security checks.
create table public.ge_bot_campaign_links (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 sub_id text not null check (sub_id ~ '^[a-zA-Z0-9]{1,40}$'),
 origin_url text not null check (length(origin_url) <= 2048),
 short_link text not null check (length(short_link) <= 2048),
 created_at timestamptz not null default now(),
 unique(user_id,sub_id)
);
alter table public.ge_bot_campaign_links enable row level security;
revoke all on public.ge_bot_campaign_links from anon, authenticated;
grant select on public.ge_bot_campaign_links to authenticated;
create policy campaign_owner_read on public.ge_bot_campaign_links for select to authenticated using ((select auth.uid()) = user_id);
-- Writes reserved for trusted server after successful provider response.
-- No client insert/update/delete grants.
