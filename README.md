# JobTrackr

JobTrackr is a command-line application built with **Python** and **SQLite** for tracking job applications.

The project demonstrates basic database design, SQL queries, and backend logic using Python.

---

## Features

- Add job applications
- View saved applications
- Update application status
- Delete applications

---

## Tech Stack

- Python
- SQLite
- SQL

---

## Project Structure

```
jobtrackr/
│
├ main.py        # CLI interface
├ database.py    # database logic
├ schema.sql     # database schema
└ .gitignore
```

---

## Database Schema

```sql
CREATE TABLE applications (
    id INTEGER PRIMARY KEY,
    company TEXT,
    role TEXT,
    status TEXT,
    date_applied TEXT
);
```

---

## Running the Project

Clone the repository:

```
git clone https://github.com/michhali/jobtrackr.git
```

Navigate into the folder:

```
cd jobtrackr
```

Run the application:

```
python main.py
```

---

## Example Menu

```
1. Add application
2. View applications
3. Update status
4. Delete application
5. Exit
```

---

## Example Output

```
ID: 1 | Company: Google | Role: Software Engineer Intern | Status: Applied | Date: 2026-03-10
```

---

## Author

**Mihail Maravelias**  
Software Engineering Student  
University of Victoria
