create schema if not exists av_private;
revoke all on schema av_private from public, anon, authenticated;
create table public.agent_events(
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null references auth.users(id) on delete cascade,
 agent_id uuid not null,
 record_id uuid not null,
 record_type text not null,
 action text not null check(action in ('INSERT','UPDATE','DELETE')),
 created_at timestamptz not null default now()
);
create index agent_events_owner_time on public.agent_events(owner_id,created_at desc);
create index agent_events_agent on public.agent_events(agent_id);
alter table public.agent_events enable row level security;
revoke all on public.agent_events from anon,authenticated;
grant select on public.agent_events to authenticated;
create policy owner_events on public.agent_events for select to authenticated using(owner_id=(select auth.uid()));
create function av_private.capture_agent_event() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if TG_OP='DELETE' then
 insert into public.agent_events(owner_id,agent_id,record_id,record_type,action) values(OLD.owner_id,OLD.agent_id,OLD.id,TG_TABLE_NAME,TG_OP);
 return OLD;
 else
 insert into public.agent_events(owner_id,agent_id,record_id,record_type,action) values(NEW.owner_id,NEW.agent_id,NEW.id,TG_TABLE_NAME,TG_OP);
 return NEW;
 end if;
end $$;
revoke all on function av_private.capture_agent_event() from public,anon,authenticated;
do $$ declare t text; begin
 foreach t in array array['agent_knowledge','agent_lessons','agent_tasks','agent_assessments'] loop
 execute format('create trigger capture_career_event after insert or update or delete on public.%I for each row execute function av_private.capture_agent_event()',t);
 end loop;
end $$;
