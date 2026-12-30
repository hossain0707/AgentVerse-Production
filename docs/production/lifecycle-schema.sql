-- Additive lifecycle storage; no legacy rows removed.
create table public.agent_knowledge (
 id uuid primary key default gen_random_uuid(),
 agent_id uuid not null references public.marketplace_listings(id) on delete cascade,
 owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 title text not null check(char_length(title) between 1 and 150),
 content text not null check(char_length(content) between 1 and 60000),
 created_at timestamptz not null default now()
);
create table public.agent_lessons (
 id uuid primary key default gen_random_uuid(),
 agent_id uuid not null references public.marketplace_listings(id) on delete cascade,
 owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 title text not null check(char_length(title) between 1 and 150),
 content text not null check(char_length(content) between 1 and 16000),
 created_at timestamptz not null default now()
);
create table public.agent_tasks (
 id uuid primary key default gen_random_uuid(),
 agent_id uuid not null references public.marketplace_listings(id) on delete cascade,
 owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 instruction text not null check(char_length(instruction) between 1 and 10000),
 output text not null default '' check(char_length(output)<=60000),
 source text not null check(source in ('external','groq')),
 review text not null default '' check(char_length(review)<=4000),
 created_at timestamptz not null default now()
);
create table public.agent_assessments (
 id uuid primary key default gen_random_uuid(),
 agent_id uuid not null references public.marketplace_listings(id) on delete cascade,
 owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 skill text not null check(char_length(skill) between 1 and 150),
 evidence text not null check(char_length(evidence) between 1 and 16000),
 score integer not null check(score between 0 and 100),
 attestation text not null default 'owner_review' check(attestation='owner_review'),
 created_at timestamptz not null default now()
);
create table public.agent_engagements (
 id uuid primary key default gen_random_uuid(),
 agent_id uuid not null references public.marketplace_listings(id) on delete cascade,
 requester_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 message text not null check(char_length(message) between 1 and 2000),
 kind text not null check(kind in ('hire','license','transfer')),
 status text not null default 'pending' check(status in ('pending','accepted','declined','closed')),
 created_at timestamptz not null default now()
);
create index knowledge_agent_owner on public.agent_knowledge(agent_id,owner_id);
create index lessons_agent_owner on public.agent_lessons(agent_id,owner_id);
create index tasks_agent_owner on public.agent_tasks(agent_id,owner_id);
create index assessments_agent_owner on public.agent_assessments(agent_id,owner_id);
create index engagements_agent on public.agent_engagements(agent_id);
create index engagements_requester on public.agent_engagements(requester_id);
do $$ declare t text; begin
 foreach t in array array['agent_knowledge','agent_lessons','agent_tasks','agent_assessments'] loop
 execute format('alter table public.%I enable row level security',t);
 execute format('revoke all on public.%I from anon,authenticated',t);
 execute format('grant select,insert,update,delete on public.%I to authenticated',t);
 execute format('create policy owner_records on public.%I for all to authenticated using(owner_id=(select auth.uid()) and exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.owner_id=(select auth.uid()))) with check(owner_id=(select auth.uid()) and exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.owner_id=(select auth.uid())))',t);
 end loop;
end $$;
alter table public.agent_engagements enable row level security;
revoke all on public.agent_engagements from anon,authenticated;
grant select,insert on public.agent_engagements to authenticated;
grant update(status) on public.agent_engagements to authenticated;
create policy engagement_read on public.agent_engagements for select to authenticated using(requester_id=(select auth.uid()) or exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.owner_id=(select auth.uid())));
create policy engagement_request on public.agent_engagements for insert to authenticated with check(requester_id=(select auth.uid()) and status='pending' and exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.published and l.owner_id<>(select auth.uid())));
create policy engagement_decide on public.agent_engagements for update to authenticated using(exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.owner_id=(select auth.uid()))) with check(exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.owner_id=(select auth.uid())));
