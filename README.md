# Expense Tracking & Budget Management System
### (Now running on FastAPI + Supabase + GitHub + Postman)

A FastAPI-powered budgeting platform with JWT authentication. Users can
record expenses, categorize transactions, set monthly budgets, generate
reports, and visualize spending trends through a dashboard.

This version stores all data in **Supabase** (hosted Postgres) instead of
a local SQLite file. The website, login flow, and every page look and
behave **exactly the same** as before — only the storage layer changed.

---

## What changed vs. the original SQLite version

| File | Changed? | Why |
|---|---|---|
| `database.py` | **Rewritten** | Every function (`create_user`, `get_user_by_username`, `add_expense`, `get_expenses`, `delete_expense`, `set_budget`, `get_budgets`) now talks to Supabase via the `supabase-py` client instead of `sqlite3`. Function names, arguments, and return shapes are identical, so nothing else had to change. |
| `main.py` | **Minimally patched** | Added `from supabase import create_client` and Supabase client setup (per assignment requirement). Added `load_dotenv()` so local `.env` values are picked up. Every route, every redirect, every template call is untouched. |
| `auth.py` | **Unchanged** | Password hashing and JWT logic don't depend on the database engine. |
| `templates/*.html` | **Unchanged** | Same UI, same forms, same field names. |
| `static/style.css` | **Unchanged** | Same styling. |
| `requirements.txt` | **Updated** | Added `supabase` and `python-dotenv`. |
| `supabase_schema.sql` | **New** | SQL script to create the `users`, `expenses`, `budgets` tables in Supabase. |
| `.env.example` | **New** | Template showing the two environment variables the app needs. |
| `.gitignore` | **New** | Keeps `.env` and local junk out of GitHub. |

---

## Project Structure

```
expense_tracker/
├── main.py                 # FastAPI app: all page + form routes (Supabase client added)
├── database.py              # Supabase functions (was SQLite)
├── auth.py                   # Password hashing + JWT token helpers (unchanged)
├── requirements.txt
├── supabase_schema.sql        # Run this in Supabase SQL Editor first
├── .env.example
├── .gitignore
├── templates/                   # HTML pages (Jinja2) - unchanged
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── expenses.html
│   ├── budgets.html
│   └── reports.html
└── static/
    └── style.css               # unchanged
```

---

## Setup

### 1. Create the tables in Supabase
Open your Supabase project → **SQL Editor** → New query → paste the
contents of `supabase_schema.sql` → Run.

### 2. Get your Supabase credentials
Project Settings → **Data API** → copy the **Project URL**.
Project Settings → **API Keys** → copy the **anon / publishable** key.

### 3. Configure environment variables locally
```bash
cp .env.example .env
```
Edit `.env` and paste in your real `SUPABASE_URL` and `SUPABASE_KEY`.

### 4. Install dependencies
```bash
pip install -r requirements.txt
# (use --break-system-packages if your pip asks for it)
```

### 5. Run the server
```bash
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000`, register an account, log in, and start
adding expenses and budgets — now stored in Supabase.

---

## How It Works (quick overview)

- **Registration / Login**: passwords are hashed with `hashlib.sha256`.
  The hash is stored in the Supabase `users` table.
- **JWT Authentication via cookie**: unchanged. After login, the server
  creates a JWT and stores it in an `httponly` cookie called `token`.
  Every protected route calls `get_logged_in_user()`, which decodes the
  cookie and then calls `database.get_user_by_username()` — which now
  queries Supabase instead of SQLite.
- **Expenses**: stored in the Supabase `expenses` table (`amount`,
  `category`, `description`, `date`), tied to `user_id`.
- **Budgets**: stored in the Supabase `budgets` table, one row per
  `(user_id, category, month)`.
- **Dashboard / Reports**: `build_summary()` in `main.py` is completely
  unchanged — it just calls `database.get_expenses()` and
  `database.get_budgets()`, which now happen to return data fetched from
  Supabase instead of a local file.

---

## Notes

- This project does its **own** username/password + JWT authentication —
  it does **not** use Supabase Auth. The `users` table is a plain custom
  table for that reason.
- The Supabase **publishable (anon) key** is used from the server only
  (this is a server-rendered app — the key is never sent to the browser).
  Row Level Security is enabled with permissive policies so the app can
  read/write; all actual access control happens in FastAPI via the JWT
  cookie + `user_id` filters in `database.py`.
- This is an academic / proof-of-concept project, not a production system.
