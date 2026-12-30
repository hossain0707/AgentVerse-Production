create table public.marketplace_listings (
id uuid primary key default gen_random_uuid(),
owner_id uuid not null references auth.users(id) on delete cascade,
name text not null check (char_length(trim(name)) between 1 and 100),
role text not null check (char_length(trim(role)) between 1 and 120),
description text not null default '' check (char_length(description)<=4000),
category text not null default 'General' check (category in ('Research','Engineering','Data','Writing','Support','General')),
published boolean not null default false,
created_at timestamptz not null default now()
);
create index marketplace_listing_owner on public.marketplace_listings(owner_id);
create index marketplace_listing_public on public.marketplace_listings(published,created_at desc);
create table public.marketplace_instructions (
agent_id uuid primary key references public.marketplace_listings(id) on delete cascade,
instructions text not null check (char_length(trim(instructions)) between 1 and 16000)
);
alter table public.marketplace_listings enable row level security;
alter table public.marketplace_instructions enable row level security;
revoke all on public.marketplace_listings, public.marketplace_instructions from anon, authenticated;
grant select on public.marketplace_listings to anon, authenticated;
grant insert,update,delete on public.marketplace_listings to authenticated;
grant select,insert,update,delete on public.marketplace_instructions to authenticated;
create policy listing_read on public.marketplace_listings for select to anon, authenticated using (published or owner_id=(select auth.uid()));
create policy listing_insert on public.marketplace_listings for insert to authenticated with check (owner_id=(select auth.uid()));
create policy listing_update on public.marketplace_listings for update to authenticated using (owner_id=(select auth.uid())) with check (owner_id=(select auth.uid()));
create policy listing_delete on public.marketplace_listings for delete to authenticated using (owner_id=(select auth.uid()));
create policy instructions_owner on public.marketplace_instructions for all to authenticated
using (exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.owner_id=(select auth.uid())))
with check (exists(select 1 from public.marketplace_listings l where l.id=agent_id and l.owner_id=(select auth.uid())));

create function public.create_marketplace_agent(agent_name text, agent_role text, agent_description text, agent_category text, agent_instructions text) returns uuid language plpgsql security invoker set search_path='' as $$
declare new_id uuid;
begin
if auth.uid() is null then raise exception 'Authentication required'; end if;
insert into public.marketplace_listings(owner_id,name,role,description,category) values(auth.uid(),agent_name,agent_role,agent_description,agent_category) returning id into new_id;
insert into public.marketplace_instructions(agent_id,instructions) values(new_id,agent_instructions);
return new_id;
end; $$;
revoke all on function public.create_marketplace_agent(text,text,text,text,text) from public,anon;
grant execute on function public.create_marketplace_agent(text,text,text,text,text) to authenticated;
