import sqlite3
from contextlib import contextmanager

DB_PATH = "applications.db"


class DatabaseError(Exception):
    """Raised when a SQLite operation fails."""


@contextmanager
def get_connection(db_path=None):
    """Open a connection, commit on success, roll back and wrap sqlite3 errors on failure."""
    conn = None
    try:
        conn = sqlite3.connect(db_path or DB_PATH)
        yield conn
        conn.commit()
    except sqlite3.Error as e:
        if conn is not None:
            conn.rollback()
        raise DatabaseError(f"Database error: {e}") from e
    finally:
        if conn is not None:
            conn.close()


def create_table(db_path=None):
    # IF NOT EXISTS: an existing table (and its records) is left untouched.
    with get_connection(db_path) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY,
            company TEXT,
            role TEXT,
            status TEXT,
            date_applied TEXT
        )
        """)


def add_application(company, role, status, date, db_path=None):
    if not company or not company.strip() or not role or not role.strip():
        raise ValueError("Company and role are required.")
    with get_connection(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO applications (company, role, status, date_applied) VALUES (?, ?, ?, ?)",
            (company.strip(), role.strip(), status, date)
        )
        return cur.lastrowid


def view_applications(db_path=None):
    with get_connection(db_path) as conn:
        return conn.execute("SELECT * FROM applications ORDER BY id").fetchall()


def update_status(app_id, new_status, db_path=None):
    """Return True if a row was updated, False if the ID does not exist."""
    with get_connection(db_path) as conn:
        cur = conn.execute(
            "UPDATE applications SET status = ? WHERE id = ?",
            (new_status, app_id)
        )
        return cur.rowcount > 0


def delete_application(app_id, db_path=None):
    """Return True if a row was deleted, False if the ID does not exist."""
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM applications WHERE id = ?", (app_id,))
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# Analytics queries. LOWER(TRIM(...)) makes grouping tolerant of old records
# entered as "applied ", "REJECTED", etc.
# ---------------------------------------------------------------------------

def get_status_counts(db_path=None):
    """[(status_lowercase, count), ...] for every distinct status value."""
    with get_connection(db_path) as conn:
        return conn.execute("""
            SELECT COALESCE(LOWER(TRIM(status)), '') AS status_key, COUNT(*) AS n
            FROM applications
            GROUP BY status_key
            ORDER BY n DESC
        """).fetchall()


# Column names cannot be bound as ? parameters, so they come from this fixed map.
_BREAKDOWN_COLUMNS = {"company": "company", "role": "role"}


def get_breakdown(dimension, db_path=None):
    """Per-company or per-role totals split by status.

    Returns [(name, total, applied, interview, offer, rejected), ...] ordered by total.
    Rows with an unrecognised status count toward total only.
    """
    column = _BREAKDOWN_COLUMNS[dimension]  # KeyError for anything unexpected
    query = f"""
        SELECT MIN(COALESCE(TRIM({column}), '')) AS name,
               COUNT(*) AS total,
               SUM(CASE WHEN LOWER(TRIM(status)) = ? THEN 1 ELSE 0 END),
               SUM(CASE WHEN LOWER(TRIM(status)) = ? THEN 1 ELSE 0 END),
               SUM(CASE WHEN LOWER(TRIM(status)) = ? THEN 1 ELSE 0 END),
               SUM(CASE WHEN LOWER(TRIM(status)) = ? THEN 1 ELSE 0 END)
        FROM applications
        GROUP BY LOWER(COALESCE(TRIM({column}), ''))
        ORDER BY total DESC, name
    """
    params = ("applied", "interview", "offer", "rejected")
    with get_connection(db_path) as conn:
        return conn.execute(query, params).fetchall()


def get_monthly_counts(db_path=None):
    """[('2026-03', count), ...] oldest first. Rows with an unparseable date are skipped."""
    with get_connection(db_path) as conn:
        return conn.execute("""
            SELECT strftime('%Y-%m', date_applied) AS month, COUNT(*) AS n
            FROM applications
            WHERE strftime('%Y-%m', date_applied) IS NOT NULL
            GROUP BY month
            ORDER BY month
        """).fetchall()
