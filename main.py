from database import *

create_table()

while True:
    print("\n1. Add application")
    print("2. View applications")
    print("3. Update status")
    print("4. Delete application")
    print("5. Exit")

    choice = input("Select option: ")

    if choice == "1":
        company = input("Company: ")
        role = input("Role: ")
        status = input("Status: ")
        date = input("Date applied (YYYY-MM-DD): ")

        add_application(company, role, status, date)
        print("Application added.")

    elif choice == "2":
        apps = view_applications()
        print("\nApplications:")
        for app in apps:
            print(f"ID: {app[0]} | Company: {app[1]} | Role: {app[2]} | Status: {app[3]} | Date: {app[4]}")

    elif choice == "3":
        app_id = input("Application ID: ")
        new_status = input("New status: ")
        update_status(app_id, new_status)
        print("Status updated.")

    elif choice == "4":
        app_id = input("Application ID to delete: ")
        delete_application(app_id)
        print("Application deleted.")

    elif choice == "5":
        break

    else:
        print("Invalid option. Try again.")