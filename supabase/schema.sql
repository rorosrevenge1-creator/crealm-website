-- crealm.net database: accounts, forums and staff-only changelog notes.
-- Paste this whole file into Supabase > SQL Editor > New query, and click Run. Safe to run again.

-- ---------- profiles ----------
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  username text not null,
  mc_name text,
  bio text,
  role text not null default 'player' check (role in ('player','staff','admin','banned')),
  created_at timestamptz not null default now(),
  constraint username_format check (username ~ '^[A-Za-z0-9_]{3,16}$'),
  constraint mc_name_format check (mc_name is null or mc_name ~ '^[A-Za-z0-9_]{3,16}$'),
  constraint bio_len check (bio is null or char_length(bio) <= 300)
);
create unique index if not exists profiles_username_lower on public.profiles (lower(username));

create or replace function public.is_staff() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from profiles where id = auth.uid() and role in ('staff','admin'));
$$;
create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from profiles where id = auth.uid() and role = 'admin');
$$;
create or replace function public.can_post() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from profiles where id = auth.uid() and role <> 'banned');
$$;

-- new sign-ups get a profile from the username they typed
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into profiles (id, username) values (new.id, new.raw_user_meta_data->>'username');
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users for each row execute function public.handle_new_user();

alter table public.profiles enable row level security;
drop policy if exists "profiles are public" on public.profiles;
create policy "profiles are public" on public.profiles for select using (true);
drop policy if exists "edit own profile" on public.profiles;
create policy "edit own profile" on public.profiles for update using (id = auth.uid()) with check (id = auth.uid());
-- players may only change these columns (never their role)
revoke update on public.profiles from anon, authenticated;
grant update (mc_name, bio) on public.profiles to authenticated;

-- admins change roles through this function
create or replace function public.set_role(target_username text, new_role text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Only admins can change roles'; end if;
  if new_role not in ('player','staff','admin','banned') then raise exception 'Unknown role'; end if;
  update profiles set role = new_role where lower(username) = lower(target_username);
  if not found then raise exception 'No user with that name'; end if;
end $$;
revoke execute on function public.set_role(text,text) from anon;

-- ---------- forums ----------
create table if not exists public.categories (
  id bigint generated always as identity primary key,
  slug text unique not null check (slug ~ '^[a-z0-9-]{2,32}$'),
  name text not null,
  description text,
  position int not null default 0,
  staff_only boolean not null default false,
  staff_post_only boolean not null default false  -- e.g. Announcements: everyone reads, only staff start threads
);
create table if not exists public.threads (
  id bigint generated always as identity primary key,
  category_id bigint not null references public.categories(id) on delete cascade,
  author_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  title text not null check (char_length(title) between 3 and 120),
  pinned boolean not null default false,
  locked boolean not null default false,
  created_at timestamptz not null default now(),
  last_post_at timestamptz not null default now(),
  reply_count int not null default 0
);
create index if not exists threads_cat on public.threads (category_id, pinned desc, last_post_at desc);
create table if not exists public.posts (
  id bigint generated always as identity primary key,
  thread_id bigint not null references public.threads(id) on delete cascade,
  author_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 10000),
  created_at timestamptz not null default now(),
  edited_at timestamptz
);
create index if not exists posts_thread on public.posts (thread_id, created_at);

create or replace function public.category_visible(cat bigint) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from categories c where c.id = cat and (not c.staff_only or is_staff()));
$$;
create or replace function public.thread_open(t bigint) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from threads th where th.id = t and category_visible(th.category_id) and (not th.locked or is_staff()));
$$;

-- keep reply counts and "last post" times up to date; stop players from editing thread flags
create or replace function public.after_post() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'INSERT' then
    update threads set last_post_at = new.created_at,
      reply_count = (select count(*) - 1 from posts where thread_id = new.thread_id) where id = new.thread_id;
  elsif tg_op = 'DELETE' then
    update threads set reply_count = greatest(0, (select count(*) - 1 from posts where thread_id = old.thread_id)) where id = old.thread_id;
  end if;
  return null;
end $$;
drop trigger if exists posts_count on public.posts;
create trigger posts_count after insert or delete on public.posts for each row execute function public.after_post();

create or replace function public.guard_thread() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if pg_trigger_depth() > 1 then return new; end if;  -- reply counter updates from after_post
  if not is_staff() then
    new.pinned := old.pinned; new.locked := old.locked; new.category_id := old.category_id;
    new.reply_count := old.reply_count; new.last_post_at := old.last_post_at;
  end if;
  new.author_id := old.author_id; new.created_at := old.created_at;
  return new;
end $$;
drop trigger if exists threads_guard on public.threads;
create trigger threads_guard before update on public.threads for each row execute function public.guard_thread();

create or replace function public.guard_post() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  new.author_id := old.author_id; new.thread_id := old.thread_id; new.created_at := old.created_at;
  new.edited_at := now();
  return new;
end $$;
drop trigger if exists posts_guard on public.posts;
create trigger posts_guard before update on public.posts for each row execute function public.guard_post();

alter table public.categories enable row level security;
alter table public.threads enable row level security;
alter table public.posts enable row level security;

drop policy if exists "read categories" on public.categories;
create policy "read categories" on public.categories for select using (not staff_only or is_staff());
drop policy if exists "admins manage categories" on public.categories;
create policy "admins manage categories" on public.categories for all using (is_admin()) with check (is_admin());

drop policy if exists "read threads" on public.threads;
create policy "read threads" on public.threads for select using (category_visible(category_id));
drop policy if exists "start threads" on public.threads;
create policy "start threads" on public.threads for insert to authenticated with check (
  author_id = auth.uid() and can_post() and category_visible(category_id)
  and not pinned and not locked
  and (is_staff() or not exists (select 1 from categories c where c.id = category_id and c.staff_post_only)));
drop policy if exists "edit threads" on public.threads;
create policy "edit threads" on public.threads for update to authenticated using (is_staff() or (author_id = auth.uid() and can_post()));
drop policy if exists "delete threads" on public.threads;
create policy "delete threads" on public.threads for delete to authenticated using (is_staff());

drop policy if exists "read posts" on public.posts;
create policy "read posts" on public.posts for select using (exists (select 1 from threads t where t.id = thread_id and category_visible(t.category_id)));
drop policy if exists "write posts" on public.posts;
create policy "write posts" on public.posts for insert to authenticated with check (author_id = auth.uid() and can_post() and thread_open(thread_id));
drop policy if exists "edit own posts" on public.posts;
create policy "edit own posts" on public.posts for update to authenticated using ((author_id = auth.uid() and can_post()) or is_staff());
drop policy if exists "delete posts" on public.posts;
create policy "delete posts" on public.posts for delete to authenticated using (author_id = auth.uid() or is_staff());

-- ---------- staff-only changelog notes ----------
create table if not exists public.staff_notes (
  id bigint generated always as identity primary key,
  version text not null,
  title text not null,
  body text not null,
  author_id uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists staff_notes_version on public.staff_notes (version);
alter table public.staff_notes enable row level security;
drop policy if exists "staff only" on public.staff_notes;
create policy "staff only" on public.staff_notes for all to authenticated using (is_staff()) with check (is_staff());

-- ---------- access for the website ----------
-- Let the website read and write the forum tables (row-level security still decides which rows).
grant usage on schema public to anon, authenticated;
grant select on public.profiles, public.categories, public.threads, public.posts to anon, authenticated;
grant insert, update, delete on public.threads, public.posts to authenticated;
grant insert, update, delete on public.categories to authenticated;
grant update (mc_name, bio) on public.profiles to authenticated;
grant select, insert, update, delete on public.staff_notes to authenticated;
grant execute on function public.is_staff(), public.is_admin(), public.can_post(), public.category_visible(bigint), public.thread_open(bigint) to anon, authenticated;
grant execute on function public.set_role(text, text) to authenticated;

-- ---------- starting categories ----------
insert into public.categories (slug, name, description, position, staff_only, staff_post_only) values
  ('announcements', 'Announcements', 'News and updates from the CRealm team.', 0, false, true),
  ('general', 'General', 'Talk about anything CRealm.', 1, false, false),
  ('help', 'Help and questions', 'Stuck on something? Ask here.', 2, false, false),
  ('suggestions', 'Suggestions', 'Ideas for new features and changes.', 3, false, false),
  ('bugs', 'Bug reports', 'Found something broken? Tell us how to make it happen.', 4, false, false),
  ('showcase', 'Island showcase', 'Show off your island builds.', 5, false, false),
  ('appeals', 'Ban appeals', 'Appeal a ban or mute. One thread per appeal.', 6, false, false),
  ('staff', 'Staff lounge', 'Private discussion for the staff team.', 7, true, false)
on conflict (slug) do nothing;
