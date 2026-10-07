import os
import tempfile
import unittest

from openpyxl import load_workbook

import database
import reports


class TestExcelReport(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.dir.name, "t.db")
        self.xlsx = os.path.join(self.dir.name, "r.xlsx")
        database.create_table(self.db)

    def tearDown(self):
        self.dir.cleanup()

    def seed(self):
        for company, role, status, date in [
            ("Google", "Intern", "Applied", "2026-01-05"),
            ("Google", "Analyst", "Interview", "2026-01-20"),
            ("Shopify", "Intern", "Rejected", "2026-02-02"),
            ("Shopify", "Intern", "Offer", "2026-03-15"),
        ]:
            database.add_application(company, role, status, date, self.db)

    def test_sheets_and_contents(self):
        self.seed()
        reports.export_excel(self.xlsx, self.db)
        wb = load_workbook(self.xlsx)
        self.assertEqual(wb.sheetnames,
                         ["Applications", "Summary", "Company & Position", "Monthly Trend"])

        apps = wb["Applications"]
        self.assertEqual([c.value for c in apps[1]],
                         ["ID", "Company", "Position", "Status", "Date Applied"])
        self.assertEqual(apps.max_row, 5)

        summary = {r[0].value: r[1].value for r in wb["Summary"].iter_rows(min_row=4, max_row=9)}
        self.assertEqual(summary["Total applications"], 4)
        self.assertEqual(summary["Offers"], 1)

        company_rows = [[c.value for c in r] for r in wb["Company & Position"].iter_rows(min_row=3, max_row=4)]
        self.assertEqual(company_rows[0][:2], ["Google", 2])
        self.assertEqual(wb["Monthly Trend"].max_row, 4)

    def test_charts_present(self):
        self.seed()
        reports.export_excel(self.xlsx, self.db)
        wb = load_workbook(self.xlsx)
        self.assertEqual(len(wb["Summary"]._charts), 1)
        self.assertEqual(len(wb["Company & Position"]._charts), 2)
        self.assertEqual(len(wb["Monthly Trend"]._charts), 1)

    def test_empty_database_still_exports(self):
        reports.export_excel(self.xlsx, self.db)
        wb = load_workbook(self.xlsx)
        self.assertEqual(len(wb.sheetnames), 4)
        self.assertEqual(len(wb["Monthly Trend"]._charts), 0)


if __name__ == "__main__":
    unittest.main()
