-- FRIDGEWISE database schema for Supabase
-- Paste this whole file into Supabase → SQL Editor → New query → Run.
-- Safe to run again: it only creates what is missing and replaces policies/functions.

-- ============ TABLES ============
-- Each table keeps the columns needed for security rules as real columns,
-- and the rest of the record in a jsonb column "d".

create table if not exists public.profiles (
  id    text primary key,              -- = auth.users.id
  email text,
  d     jsonb not null default '{}'      -- name, avatar, prefs
);

create table if not exists public.households (
  id    text primary key,
  name  text not null,
  owner text not null,
  code  text not null unique,
  at    bigint,
  d     jsonb not null default '{}'
);

create table if not exists public.members (
  id     text primary key,
  hid    text not null references public.households(id) on delete cascade,
  uid    text,                            -- null while an email invitation is pending
  email  text,
  role   text not null check (role in ('owner','member','viewer')),
  status text not null check (status in ('pending','accepted')),
  hname  text,                            -- household name, shown to invitees
  d      jsonb not null default '{}'
);
create index if not exists members_hid on public.members(hid);
create index if not exists members_uid on public.members(uid);

create table if not exists public.products (   -- shared catalogue for all households
  id   text primary key,
  gtin text,
  d    jsonb not null default '{}'
);
create index if not exists products_gtin on public.products(gtin);

create table if not exists public.items (       -- one row per package (product instance)
  id  text primary key,
  hid text not null references public.households(id) on delete cascade,
  d   jsonb not null default '{}'
);
create index if not exists items_hid on public.items(hid);

create table if not exists public.shopping (
  id  text primary key,
  hid text not null references public.households(id) on delete cascade,
  d   jsonb not null default '{}'
);
create index if not exists shopping_hid on public.shopping(hid);

create table if not exists public.activity (
  id  text primary key,
  hid text not null references public.households(id) on delete cascade,
  at  bigint,
  d   jsonb not null default '{}'
);
create index if not exists activity_hid_at on public.activity(hid, at desc);

create table if not exists public.notifs (
  id  text primary key,
  uid text not null,
  hid text not null references public.households(id) on delete cascade,
  d   jsonb not null default '{}'
);
create index if not exists notifs_uid on public.notifs(uid);

create table if not exists public.saved (
  id  text primary key,
  uid text not null,
  d   jsonb not null default '{}'
);

-- ============ HELPER FUNCTIONS ============
create or replace function public.is_member(h text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from members where hid = h and uid = auth.uid()::text and status = 'accepted')
$$;

create or replace function public.can_write(h text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from members where hid = h and uid = auth.uid()::text
                and status = 'accepted' and role in ('owner','member'))
$$;

create or replace function public.is_owner(h text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from members where hid = h and uid = auth.uid()::text
                and status = 'accepted' and role = 'owner')
$$;

create or replace function public.shares_household(other text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from members a join members b on a.hid = b.hid
                where a.uid = auth.uid()::text and b.uid = other
                  and a.status = 'accepted' and b.status = 'accepted')
$$;

create or replace function public.my_email() returns text
language sql stable as $$ select lower(coalesce(auth.jwt() ->> 'email', '')) $$;

-- ============ ROW LEVEL SECURITY ============
alter table public.profiles   enable row level security;
alter table public.households enable row level security;
alter table public.members    enable row level security;
alter table public.products   enable row level security;
alter table public.items      enable row level security;
alter table public.shopping   enable row level security;
alter table public.activity   enable row level security;
alter table public.notifs     enable row level security;
alter table public.saved      enable row level security;

do $$ declare r record; begin
  for r in select policyname, tablename from pg_policies where schemaname = 'public'
    and tablename in ('profiles','households','members','products','items','shopping','activity','notifs','saved')
  loop execute format('drop policy %I on public.%I', r.policyname, r.tablename); end loop;
end $$;

-- profiles: you, and people in your households
create policy p_sel on public.profiles for select to authenticated using (id = auth.uid()::text or shares_household(id));
create policy p_ins on public.profiles for insert to authenticated with check (id = auth.uid()::text);
create policy p_upd on public.profiles for update to authenticated using (id = auth.uid()::text) with check (id = auth.uid()::text);

-- households
create policy h_sel on public.households for select to authenticated using (owner = auth.uid()::text or is_member(id));
create policy h_ins on public.households for insert to authenticated with check (owner = auth.uid()::text);
create policy h_upd on public.households for update to authenticated using (is_owner(id)) with check (is_owner(id));
create policy h_del on public.households for delete to authenticated using (is_owner(id));

-- members (+ email invitations)
create policy m_sel on public.members for select to authenticated
  using (is_member(hid) or uid = auth.uid()::text or (status = 'pending' and lower(email) = my_email()));
create policy m_ins on public.members for insert to authenticated with check (
  (role = 'owner' and status = 'accepted' and uid = auth.uid()::text
     and exists (select 1 from public.households h where h.id = members.hid and h.owner = auth.uid()::text))
  or (is_owner(hid) and status = 'pending' and uid is null and role <> 'owner'));
create policy m_upd on public.members for update to authenticated
  using (is_owner(hid) or (status = 'pending' and lower(email) = my_email()))
  with check ((is_owner(hid) and role <> 'owner') or (uid = auth.uid()::text and status = 'accepted' and role <> 'owner'));
create policy m_del on public.members for delete to authenticated
  using ((is_owner(hid) and uid is distinct from auth.uid()::text)
         or (uid = auth.uid()::text and role <> 'owner')
         or (status = 'pending' and lower(email) = my_email()));

-- products: shared catalogue every signed-in user can read and improve
create policy pr_sel on public.products for select to authenticated using (true);
create policy pr_ins on public.products for insert to authenticated with check (true);
create policy pr_upd on public.products for update to authenticated using (true) with check (true);

-- household data: members read, owners/members write, viewers read only
create policy i_sel on public.items for select to authenticated using (is_member(hid));
create policy i_ins on public.items for insert to authenticated with check (can_write(hid));
create policy i_upd on public.items for update to authenticated using (can_write(hid)) with check (can_write(hid));
create policy i_del on public.items for delete to authenticated using (can_write(hid));

create policy s_sel on public.shopping for select to authenticated using (is_member(hid));
create policy s_ins on public.shopping for insert to authenticated with check (can_write(hid));
create policy s_upd on public.shopping for update to authenticated using (can_write(hid)) with check (can_write(hid));
create policy s_del on public.shopping for delete to authenticated using (can_write(hid));

create policy a_sel on public.activity for select to authenticated using (is_member(hid));
create policy a_ins on public.activity for insert to authenticated with check (is_member(hid));
create policy a_del on public.activity for delete to authenticated using (can_write(hid));

-- notifications: only your own; you may create one for someone in the same household
create policy n_sel on public.notifs for select to authenticated using (uid = auth.uid()::text);
create policy n_upd on public.notifs for update to authenticated using (uid = auth.uid()::text) with check (uid = auth.uid()::text);
create policy n_del on public.notifs for delete to authenticated using (uid = auth.uid()::text);
create policy n_ins on public.notifs for insert to authenticated with check (
  is_member(hid) and exists (select 1 from public.members m where m.hid = notifs.hid and m.uid = notifs.uid and m.status = 'accepted'));

create policy sv_all on public.saved for all to authenticated using (uid = auth.uid()::text) with check (uid = auth.uid()::text);

-- ============ RPC FUNCTIONS ============
create or replace function public.join_household(p_code text) returns text
language plpgsql security definer set search_path = public as $$
declare h public.households; me text := auth.uid()::text;
begin
  if me is null then raise exception 'Not signed in'; end if;
  select * into h from households where code = upper(trim(p_code));
  if not found then raise exception 'No household with that code'; end if;
  if exists (select 1 from members where hid = h.id and uid = me and status = 'accepted') then return h.id; end if;
  delete from members where hid = h.id and status = 'pending' and lower(email) = my_email();
  insert into members(id, hid, uid, email, role, status, hname)
    values (substr(md5(random()::text || clock_timestamp()::text), 1, 14), h.id, me, my_email(), 'member', 'accepted', h.name);
  return h.id;
end $$;

create or replace function public.transfer_ownership(p_hid text, p_uid text) returns void
language plpgsql security definer set search_path = public as $$
declare me text := auth.uid()::text;
begin
  if not is_owner(p_hid) then raise exception 'Only the owner can transfer ownership'; end if;
  if not exists (select 1 from members where hid = p_hid and uid = p_uid and status = 'accepted') then
    raise exception 'That person is not a member of this household'; end if;
  update members set role = 'member' where hid = p_hid and uid = me;
  update members set role = 'owner'  where hid = p_hid and uid = p_uid;
  update households set owner = p_uid where id = p_hid;
end $$;

revoke execute on function public.join_household(text) from anon;
revoke execute on function public.transfer_ownership(text, text) from anon;
grant execute on function public.join_household(text) to authenticated;
grant execute on function public.transfer_ownership(text, text) to authenticated;

-- ============ TABLE ACCESS ============
-- Newer Supabase projects don't grant table access to signed-in users automatically.
-- Row-level security above still decides which rows each user can see or change.
grant usage on schema public to authenticated;
grant select, insert, update, delete on
  public.profiles, public.households, public.members, public.products,
  public.items, public.shopping, public.activity, public.notifs, public.saved
  to authenticated;
grant execute on function
  public.is_member(text), public.can_write(text), public.is_owner(text),
  public.shares_household(text), public.my_email()
  to authenticated;

-- ============ PROFILE ON SIGN-UP ============
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles(id, email, d) values (
    new.id::text, lower(new.email),
    jsonb_build_object('name', coalesce(nullif(new.raw_user_meta_data ->> 'name', ''), split_part(new.email, '@', 1)),
                       'avatar', '', 'prefs', '{}'::jsonb, 'at', (extract(epoch from now()) * 1000)::bigint))
  on conflict (id) do nothing;
  return new;
end $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- ============ REALTIME ============
do $$ declare t text; begin
  foreach t in array array['profiles','households','members','items','shopping','activity','notifs'] loop
    begin execute format('alter publication supabase_realtime add table public.%I', t);
    exception when duplicate_object then null; end;
  end loop;
end $$;
