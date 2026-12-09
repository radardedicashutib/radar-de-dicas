-- Draft migration: review and test before applying to production.
create table public.ge_bot_organic_videos (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 product_name text not null check (length(trim(product_name)) between 1 and 300),
 video_url text,
 affiliate_url text,
 created_at timestamptz not null default now(),
 unique(id,user_id)
);
create table public.ge_bot_organic_metrics (
 id uuid primary key default gen_random_uuid(),
 video_id uuid not null,
 user_id uuid not null default auth.uid(),
 views bigint not null check(views>=0),
 sales bigint check(sales>=0),
 commission_brl numeric(14,2) check(commission_brl>=0),
 approximate boolean not null default true,
 observed_at timestamptz not null default now(),
 foreign key(video_id,user_id) references public.ge_bot_organic_videos(id,user_id) on delete cascade
);
alter table public.ge_bot_organic_videos enable row level security;
alter table public.ge_bot_organic_metrics enable row level security;
revoke all on public.ge_bot_organic_videos,public.ge_bot_organic_metrics from anon,authenticated;
grant select,insert,update,delete on public.ge_bot_organic_videos to authenticated;
grant select,insert on public.ge_bot_organic_metrics to authenticated;
create policy organic_video_owner on public.ge_bot_organic_videos for all to authenticated using ((select auth.uid())=user_id) with check ((select auth.uid())=user_id);
create policy organic_metric_read on public.ge_bot_organic_metrics for select to authenticated using ((select auth.uid())=user_id);
create policy organic_metric_insert on public.ge_bot_organic_metrics for insert to authenticated with check ((select auth.uid())=user_id);
create index ge_bot_video_owner_idx on public.ge_bot_organic_videos(user_id);
create index ge_bot_metrics_history_idx on public.ge_bot_organic_metrics(user_id,video_id,observed_at desc);
-- Paid entitlement enforcement must be verified against existing Radar policies before deployment.
