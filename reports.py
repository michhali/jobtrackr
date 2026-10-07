"""Excel report generation with openpyxl."""
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

import analytics
import database

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")
TITLE_FONT = Font(bold=True, size=14)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _write_table(ws, top_row, left_col, headers, rows):
    """Write a styled table; returns the last row used."""
    for j, h in enumerate(headers):
        c = ws.cell(row=top_row, column=left_col + j, value=h)
        c.fill, c.font, c.border = HEADER_FILL, HEADER_FONT, BORDER
        c.alignment = Alignment(horizontal="center")
    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            ws.cell(row=top_row + i, column=left_col + j, value=value).border = BORDER
    return top_row + len(rows)


def _set_widths(ws, widths):
    for col, width in widths.items():
        ws.column_dimensions[col].width = width


def _applications_sheet(ws, apps):
    ws.title = "Applications"
    _write_table(ws, 1, 1, ["ID", "Company", "Position", "Status", "Date Applied"], apps)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:E{max(len(apps) + 1, 2)}"
    _set_widths(ws, {"A": 6, "B": 28, "C": 32, "D": 14, "E": 14})


def _summary_sheet(ws, summary):
    ws.title = "Summary"
    ws["A1"] = "JobTrackr - Summary Statistics"
    ws["A1"].font = TITLE_FONT

    metrics = [
        ("Total applications", summary["total"]),
        ("Interviews (current status)", summary["interview"]),
        ("Offers", summary["offer"]),
        ("Rejections", summary["rejected"]),
        ("Still waiting (Applied)", summary["applied"]),
        ("Unrecognised status", summary["other"]),
    ]
    _write_table(ws, 3, 1, ["Metric", "Value"], metrics)

    rates = [
        ("Response rate", summary["response_rate"] / 100),
        ("Interview rate (estimate)", summary["interview_rate"] / 100),
        ("Offer rate", summary["offer_rate"] / 100),
        ("Rejection rate", summary["rejection_rate"] / 100),
    ]
    last = _write_table(ws, 11, 1, ["Rate", "Value"], rates)
    for r in range(12, last + 1):
        ws.cell(row=r, column=2).number_format = "0.0%"

    ws.cell(row=last + 2, column=1, value=analytics.NOTE_RATES).font = Font(italic=True)
    ws.cell(row=last + 3, column=1, value=analytics.NOTE_INTERVIEW).font = Font(italic=True)

    status_rows = [(s, summary[s.lower()]) for s in analytics.STATUSES]
    end = _write_table(ws, 3, 4, ["Status", "Count"], status_rows)
    _set_widths(ws, {"A": 30, "B": 12, "C": 4, "D": 14, "E": 10})

    if summary["recognized"]:
        pie = PieChart()
        pie.title = "Applications by Status"
        pie.add_data(Reference(ws, min_col=5, min_row=3, max_row=end), titles_from_data=True)
        pie.set_categories(Reference(ws, min_col=4, min_row=4, max_row=end))
        pie.height, pie.width = 8, 12
        ws.add_chart(pie, "G3")


BREAKDOWN_HEADERS = ["Total", "Applied", "Interview", "Offer", "Rejected"]


def _breakdown_sheet(ws, companies, roles):
    ws.title = "Company & Position"
    ws["A1"] = "Applications by Company"
    ws["A1"].font = TITLE_FONT
    c_end = _write_table(ws, 2, 1, ["Company"] + BREAKDOWN_HEADERS, companies)

    ws.cell(row=c_end + 3, column=1, value="Applications by Position").font = TITLE_FONT
    r_top = c_end + 4
    r_end = _write_table(ws, r_top, 1, ["Position"] + BREAKDOWN_HEADERS, roles)

    _set_widths(ws, {"A": 32, "B": 8, "C": 10, "D": 11, "E": 8, "F": 10})

    for top, end, title, anchor in ((2, c_end, "Applications per Company", "H2"),
                                    (r_top, r_end, "Applications per Position", f"H{r_top}")):
        if end > top:
            chart = BarChart()
            chart.type, chart.title = "bar", title
            chart.add_data(Reference(ws, min_col=2, min_row=top, max_row=end), titles_from_data=True)
            chart.set_categories(Reference(ws, min_col=1, min_row=top + 1, max_row=end))
            chart.legend = None
            chart.height, chart.width = 8, 14
            ws.add_chart(chart, anchor)


def _monthly_sheet(ws, monthly):
    ws.title = "Monthly Trend"
    end = _write_table(ws, 1, 1, ["Month", "Applications"], monthly)
    _set_widths(ws, {"A": 12, "B": 14})
    if monthly:
        chart = LineChart()
        chart.title = "Applications per Month"
        chart.add_data(Reference(ws, min_col=2, min_row=1, max_row=end), titles_from_data=True)
        chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=end))
        chart.legend = None
        chart.height, chart.width = 8, 14
        ws.add_chart(chart, "D2")


def export_excel(path, db_path=None):
    """Write the 4-sheet report to `path`. Raises DatabaseError or OSError on failure."""
    apps = database.view_applications(db_path)
    summary = analytics.build_summary(database.get_status_counts(db_path))
    companies = database.get_breakdown("company", db_path)
    roles = database.get_breakdown("role", db_path)
    monthly = database.get_monthly_counts(db_path)

    wb = Workbook()
    _applications_sheet(wb.active, apps)
    _summary_sheet(wb.create_sheet(), summary)
    _breakdown_sheet(wb.create_sheet(), companies, roles)
    _monthly_sheet(wb.create_sheet(), monthly)
    wb.save(path)
    return path
