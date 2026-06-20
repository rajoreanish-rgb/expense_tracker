# database.py
# This file used to talk to a local SQLite file. It now talks to Supabase
# (a hosted Postgres database) using the official "supabase" Python client.
#
# IMPORTANT: every function below has the EXACT SAME NAME and the EXACT
# SAME RETURN SHAPE (dicts / lists of dicts) as the old SQLite version.
# That means main.py did not have to change how it calls these functions -
# only what happens *inside* them changed.

import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load variables from a local .env file (if present). This makes
# database.py self-sufficient even if it is ever imported before main.py
# runs its own load_dotenv() call (for example, in a standalone script
# or a test file).
load_dotenv()

# ---------------- Supabase client setup ----------------
# The URL and key are read from environment variables so that no secret
# ever has to be hard-coded into the source file (and so the same code
# works locally and on Render). See the "Environment Variables" section
# of the deployment instructions for how these get set.

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "SUPABASE_URL and SUPABASE_KEY environment variables must be set. "
        "Create a .env file locally (see .env.example) or set them in your "
        "Render service's Environment settings."
    )

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def init_db():
    # Tables now live in Supabase and are created once via the SQL scripts
    # provided separately (see supabase_schema.sql). There is nothing to
    # create at app startup anymore - this function is kept (doing nothing)
    # purely so main.py can still call database.init_db() without changes.
    pass


# ---------------- USER FUNCTIONS ----------------

def create_user(username, password_hash):
    # Returns True if the user was created, False if the username is taken.
    try:
        supabase.table("users").insert({
            "username": username,
            "password_hash": password_hash
        }).execute()
        return True
    except Exception:
        # The "users" table has a UNIQUE constraint on username, so a
        # duplicate username raises an error here, same as the old
        # sqlite3.IntegrityError case.
        return False


def get_user_by_username(username):
    response = (
        supabase.table("users")
        .select("id, username, password_hash")
        .eq("username", username)
        .execute()
    )

    rows = response.data
    if not rows:
        return None

    row = rows[0]
    user = {
        "id": row["id"],
        "username": row["username"],
        "password_hash": row["password_hash"]
    }
    return user


# ---------------- EXPENSE FUNCTIONS ----------------

def add_expense(user_id, amount, category, description, date):
    response = (
        supabase.table("expenses")
        .insert({
            "user_id": user_id,
            "amount": amount,
            "category": category,
            "description": description,
            "date": date
        })
        .execute()
    )
    new_id = response.data[0]["id"]
    return new_id


def get_expenses(user_id, month=None):
    # If month is given (format "YYYY-MM"), only return expenses from that month.
    query = (
        supabase.table("expenses")
        .select("id, amount, category, description, date")
        .eq("user_id", user_id)
    )

    if month:
        # "date" is stored as plain text like "2026-06-15", so a
        # "starts with YYYY-MM" filter is the same as the old SQL LIKE.
        query = query.gte("date", month + "-01").lte("date", month + "-31")

    response = query.order("date", desc=True).execute()
    rows = response.data

    expenses = []
    for row in rows:
        expense = {
            "id": row["id"],
            "amount": row["amount"],
            "category": row["category"],
            "description": row["description"],
            "date": row["date"]
        }
        expenses.append(expense)

    return expenses


def delete_expense(expense_id, user_id):
    response = (
        supabase.table("expenses")
        .delete()
        .eq("id", expense_id)
        .eq("user_id", user_id)
        .execute()
    )
    deleted = len(response.data) > 0
    return deleted


# ---------------- BUDGET FUNCTIONS ----------------

def set_budget(user_id, category, month, amount):
    # check if a budget already exists for this user/category/month
    existing_response = (
        supabase.table("budgets")
        .select("id")
        .eq("user_id", user_id)
        .eq("category", category)
        .eq("month", month)
        .execute()
    )
    existing = existing_response.data

    if existing:
        supabase.table("budgets").update({
            "amount": amount
        }).eq("id", existing[0]["id"]).execute()
    else:
        supabase.table("budgets").insert({
            "user_id": user_id,
            "category": category,
            "month": month,
            "amount": amount
        }).execute()


def get_budgets(user_id, month):
    response = (
        supabase.table("budgets")
        .select("category, amount")
        .eq("user_id", user_id)
        .eq("month", month)
        .execute()
    )
    rows = response.data

    budgets = {}
    for row in rows:
        budgets[row["category"]] = row["amount"]

    return budgets
