-- Mi Rutina: one private space per account.
-- Run once in Supabase > SQL Editor (it can be run again safely).

-- Who can use the app. To let a new account in, add its email here and run this file again.
create or replace function public.is_member()
returns boolean
language sql
stable
set search_path = ''
as $$
  select coalesce(auth.jwt() ->> 'email', '') in (
    'admin@gymapp.example.com',
    'annia@gymapp.example.com',
    'luis@gymapp.example.com',
    'arath@gymapp.example.com',
    'gabs@gymapp.example.com'
  );
$$;

-- Every record is one JSON document whose id says what it is
-- (plan, profile, foods, log-YYYY-MM-DD, meas-, body-, wk-).
create table if not exists public.docs (
  user_id uuid not null references auth.users (id) on delete cascade,
  id text not null check (char_length(id) between 1 and 100),
  data jsonb not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, id)
);

alter table public.docs enable row level security;

-- Each account reads and writes only its own documents, and only listed accounts get in.
drop policy if exists "own docs" on public.docs;
create policy "own docs" on public.docs
  for all
  to authenticated
  using (public.is_member() and user_id = (select auth.uid()))
  with check (public.is_member() and user_id = (select auth.uid()));

-- The app (signed-in accounts) only reads, saves and deletes rows; service_role is for admin work.
revoke all on table public.docs from anon, authenticated, public;
grant select, insert, update, delete on table public.docs to authenticated;
grant all on table public.docs to service_role;

revoke execute on function public.is_member() from anon, public;
grant execute on function public.is_member() to authenticated;
