from datetime import datetime

import analytics
import database
from database import DatabaseError


# ---------- input helpers ----------

def ask_text(prompt):
    """Ask until the user enters something non-empty."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def parse_date(text):
    """Return text if it is a real YYYY-MM-DD date, else None."""
    try:
        datetime.strptime(text.strip(), "%Y-%m-%d")
        return text.strip()
    except ValueError:
        return None


def ask_date(prompt):
    while True:
        date = parse_date(input(prompt))
        if date:
            return date
        print("Invalid date. Use YYYY-MM-DD (for example 2026-03-10).")


def ask_status():
    print("Status:")
    for i, s in enumerate(analytics.STATUSES, start=1):
        print(f"  {i}. {s}")
    while True:
        choice = input("Choose status (number or name): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(analytics.STATUSES):
            return analytics.STATUSES[int(choice) - 1]
        status = analytics.normalize_status(choice)
        if status:
            return status
        print(f"Please enter a number 1-{len(analytics.STATUSES)} or a valid status name.")


def ask_id(prompt):
    while True:
        text = input(prompt).strip()
        if text.isdigit():
            return int(text)
        print("Please enter a numeric ID.")


# ---------- menu actions ----------

def add():
    company = ask_text("Company: ")
    role = ask_text("Role: ")
    status = ask_status()
    date = ask_date("Date applied (YYYY-MM-DD): ")
    database.add_application(company, role, status, date)
    print("Application added.")


def view():
    apps = database.view_applications()
    print("\nApplications:")
    if not apps:
        print("(none yet)")
    for app in apps:
        print(f"ID: {app[0]} | Company: {app[1]} | Role: {app[2]} | Status: {app[3]} | Date: {app[4]}")


def update():
    app_id = ask_id("Application ID: ")
    new_status = ask_status()
    if database.update_status(app_id, new_status):
        print("Status updated.")
    else:
        print(f"No application with ID {app_id}.")


def delete():
    app_id = ask_id("Application ID to delete: ")
    if database.delete_application(app_id):
        print("Application deleted.")
    else:
        print(f"No application with ID {app_id}.")


def show_analytics():
    summary = analytics.build_summary(database.get_status_counts())
    print()
    print(analytics.format_summary(summary))
    print()
    print(analytics.format_breakdown("By Company", database.get_breakdown("company")))
    print()
    print(analytics.format_breakdown("By Position", database.get_breakdown("role")))
    print()
    print(analytics.format_monthly(database.get_monthly_counts()))


def export_report():
    import reports  # imported here so the rest of the app works without openpyxl

    path = input("Output file [jobtrackr_report.xlsx]: ").strip() or "jobtrackr_report.xlsx"
    if not path.lower().endswith(".xlsx"):
        path += ".xlsx"
    reports.export_excel(path)
    print(f"Report saved to {path}")


ACTIONS = {
    "1": add,
    "2": view,
    "3": update,
    "4": delete,
    "5": show_analytics,
    "6": export_report,
}


def main():
    try:
        database.create_table()
    except DatabaseError as e:
        print(e)
        return

    while True:
        print("\n1. Add application")
        print("2. View applications")
        print("3. Update status")
        print("4. Delete application")
        print("5. View analytics")
        print("6. Export Excel report")
        print("7. Exit")

        choice = input("Select option: ").strip()
        if choice == "7":
            break
        action = ACTIONS.get(choice)
        if action is None:
            print("Invalid option. Try again.")
            continue
        try:
            action()
        except DatabaseError as e:
            print(e)
        except ImportError:
            print("openpyxl is not installed. Run: pip install -r requirements.txt")
        except OSError as e:
            print(f"Could not write file ({e}). Is it open in Excel?")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")
