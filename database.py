import sqlite3

conn = sqlite3.connect("applications.db")
cursor = conn.cursor()

def create_table():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY,
        company TEXT,
        role TEXT,
        status TEXT,
        date_applied TEXT
    )
    """)
    conn.commit()

def add_application(company, role, status, date):
    cursor.execute(
        "INSERT INTO applications (company, role, status, date_applied) VALUES (?, ?, ?, ?)",
        (company, role, status, date)
    )
    conn.commit()

def view_applications():
    cursor.execute("SELECT * FROM applications")
    return cursor.fetchall()

def update_status(app_id, new_status):
    cursor.execute(
        "UPDATE applications SET status = ? WHERE id = ?",
        (new_status, app_id)
    )
    conn.commit()

def delete_application(app_id):
    cursor.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()