revoke insert,update on public.marketplace_listings from authenticated;
grant insert(owner_id,name,role,description,category,published) on public.marketplace_listings to authenticated;
grant update(name,role,description,category,published) on public.marketplace_listings to authenticated;
revoke insert on public.agent_engagements from authenticated;
grant insert(agent_id,requester_id,message,kind) on public.agent_engagements to authenticated;
