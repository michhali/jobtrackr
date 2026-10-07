# JobTrackr

JobTrackr is a command-line application built with **Python** and **SQLite** for tracking job applications. It stores applications in a local database, analyses them with SQL, and exports a formatted Excel report.

---

## Features

- Add, view, update, and delete job applications
- Input validation (required fields, `YYYY-MM-DD` dates, fixed list of statuses, numeric IDs)
- **Analytics** computed with SQL (`COUNT`, `GROUP BY`, `SUM(CASE ...)`):
  - total applications and counts of applied / interview / offer / rejected
  - response, interview, offer, and rejection rates
  - breakdown by company, by position, and by status
  - applications per month (trend over time)
- **Excel report** (`openpyxl`) with four worksheets and charts
- Automated tests (`unittest`)

---

## Installation

Requires Python 3.9+.

```
git clone https://github.com/michhali/jobtrackr.git
cd jobtrackr
pip install -r requirements.txt
python main.py
```

`openpyxl` is only needed for the Excel export; everything else uses the standard library.

The database file `applications.db` is created in the folder you run the program from. Existing databases are reused and no records are modified or removed on startup.

---

## Usage

```
1. Add application
2. View applications
3. Update status
4. Delete application
5. View analytics
6. Export Excel report
7. Exit
```

Statuses are chosen from: **Applied, Interview, Offer, Rejected**.

### Sample output - View applications

```
ID: 1 | Company: Google | Role: Software Engineer Intern | Status: Applied | Date: 2026-01-12
ID: 2 | Company: Google | Role: Data Analyst Intern | Status: Interview | Date: 2026-01-28
```

### Sample output - View analytics

```
=== Application Summary ===
Total applications : 6
  Applied (waiting): 1
  Interview        : 2
  Offer            : 1
  Rejected         : 1
  Unrecognised     : 1 (excluded from rates)

Response rate  : 80.0%
Interview rate : 60.0% (estimate)
Offer rate     : 20.0%
Rejection rate : 20.0%

=== By Company ===
Name                         Total  Appl  Intv Offer   Rej
Google                           2     1     1     0     0
Shopify                          2     0     0     1     1
Amazon                           1     0     0     0     0
Microsoft                        1     0     1     0     0

=== Applications per Month ===
2026-01  ## 2
2026-02  ## 2
2026-03  ## 2
```

### Excel report

Option 6 writes an `.xlsx` file (default `jobtrackr_report.xlsx`) with:

| Worksheet | Contents |
|---|---|
| Applications | Every record, styled header, frozen header row, filters |
| Summary | Totals, rates, status table, pie chart of statuses |
| Company & Position | Counts per company and per position split by status, bar charts |
| Monthly Trend | Applications per month, line chart |

---

## How the statistics are calculated

- **Response rate** = (Interview + Offer + Rejected) / applications with a recognised status
- **Interview rate** = (Interview + Offer) / applications with a recognised status
- **Offer rate** and **Rejection rate** = count / applications with a recognised status

**The interview rate is an estimate.** The database stores only each application's *current* status, not its history. Someone who interviewed and was then rejected is counted as Rejected, not Interview, so the true interview rate may be higher than reported.

**Only recognised statuses are used in rates.** Matching ignores case and surrounding spaces (`" interview "` counts as Interview). Any other value (for example an old free-text entry like `ghosted`) is shown as "Unrecognised" and excluded from the rate calculations, so it cannot distort them. It still counts in the total. The unrecognised value is not modified in the database.

---

## Project Structure

```
jobtrackr/
├ main.py            # command-line interface and input validation
├ database.py        # SQLite access: CRUD and analytics queries
├ analytics.py       # rate calculations and text formatting (no database access)
├ reports.py         # Excel report generation (openpyxl)
├ schema.sql         # database schema
├ requirements.txt
└ tests/             # unittest suite
```

---

## Database Schema

```sql
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY,
    company TEXT,
    role TEXT,
    status TEXT,
    date_applied TEXT
);
```

All queries use parameterized `?` placeholders. Database errors are caught and shown as messages instead of crashing the program.

---

## Running the Tests

```
python -m unittest -v
```

The tests use temporary databases and never touch `applications.db`. They cover CRUD operations, the SQL aggregate queries, rate calculations (including empty data and unrecognised statuses), date validation, and the Excel output.

---

## Limitations

- Only the current status of each application is stored (no status history).
- The Excel charts were checked by confirming they are present in the generated file; open the report in Excel to view them.
- Single-user, local SQLite database.

---

## Author

**Mihail Maravelias**  
Software Engineering Student  
University of Victoria
