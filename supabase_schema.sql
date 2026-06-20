-- supabase_schema.sql
-- Run this once in the Supabase SQL Editor (Project -> SQL Editor -> New query)
-- before starting the app. It creates the 3 tables this project needs:
-- users, expenses, budgets - matching exactly what database.py expects.
--
-- NOTE ON AUTH: This project does its OWN username/password + JWT
-- authentication in auth.py (it does NOT use Supabase Auth / auth.users).
-- That's why "users" below is a plain custom table, not Supabase's
-- built-in auth schema. This keeps the existing login/register code
-- working unchanged, as required.

-- ---------------- USERS ----------------
create table if not exists public.users (
    id serial primary key,
    username text unique not null,
    password_hash text not null,
    created_at timestamptz not null default now()
);

-- ---------------- EXPENSES ----------------
create table if not exists public.expenses (
    id serial primary key,
    user_id integer not null references public.users(id) on delete cascade,
    amount numeric(12, 2) not null,
    category text not null,
    description text default '',
    date text not null,  -- stored as "YYYY-MM-DD" text, same format the app already uses
    created_at timestamptz not null default now()
);

-- Speeds up "get expenses for this user, this month" lookups.
create index if not exists idx_expenses_user_id on public.expenses(user_id);
create index if not exists idx_expenses_user_date on public.expenses(user_id, date);

-- ---------------- BUDGETS ----------------
create table if not exists public.budgets (
    id serial primary key,
    user_id integer not null references public.users(id) on delete cascade,
    category text not null,
    month text not null,  -- stored as "YYYY-MM" text
    amount numeric(12, 2) not null,
    created_at timestamptz not null default now(),
    unique (user_id, category, month)
);

create index if not exists idx_budgets_user_month on public.budgets(user_id, month);


-- ---------------- ROW LEVEL SECURITY ----------------
-- The app uses the Supabase "publishable" (anon) key from the server side
-- only (never exposed to the browser - this is a server-rendered Jinja2
-- app, not a client-side JS app). All access control (who can see/edit
-- which rows) is enforced by the FastAPI app itself via the JWT cookie
-- and the user_id WHERE/eq() filters in database.py.
--
-- RLS is enabled with permissive policies so the anon/publishable key can
-- perform the operations the app needs. If you want stricter database-level
-- security as well, switch the app to use the Supabase "service_role" key
-- instead (keep it server-side only, never in browser code) and you can
-- leave RLS enabled with NO policies (service_role bypasses RLS entirely).

alter table public.users enable row level security;
alter table public.expenses enable row level security;
alter table public.budgets enable row level security;

drop policy if exists "Allow all - users" on public.users;
create policy "Allow all - users"
    on public.users
    for all
    using (true)
    with check (true);

drop policy if exists "Allow all - expenses" on public.expenses;
create policy "Allow all - expenses"
    on public.expenses
    for all
    using (true)
    with check (true);

drop policy if exists "Allow all - budgets" on public.budgets;
create policy "Allow all - budgets"
    on public.budgets
    for all
    using (true)
    with check (true);
