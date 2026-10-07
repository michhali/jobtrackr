import os
import sqlite3
import tempfile
from contextlib import closing
import unittest

import database


class DatabaseTestCase(unittest.TestCase):
    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        database.create_table(self.db)

    def tearDown(self):
        os.remove(self.db)

    def add(self, company, role, status, date):
        return database.add_application(company, role, status, date, self.db)


class TestCrud(DatabaseTestCase):
    def test_add_and_view(self):
        app_id = self.add("Google", "Intern", "Applied", "2026-03-10")
        self.assertEqual(database.view_applications(self.db),
                         [(app_id, "Google", "Intern", "Applied", "2026-03-10")])

    def test_blank_company_rejected(self):
        with self.assertRaises(ValueError):
            self.add("  ", "Intern", "Applied", "2026-03-10")
        self.assertEqual(database.view_applications(self.db), [])

    def test_update_status(self):
        app_id = self.add("A", "Dev", "Applied", "2026-01-01")
        self.assertTrue(database.update_status(app_id, "Offer", self.db))
        self.assertEqual(database.view_applications(self.db)[0][3], "Offer")

    def test_update_missing_id_returns_false(self):
        self.assertFalse(database.update_status(999, "Offer", self.db))

    def test_delete(self):
        app_id = self.add("A", "Dev", "Applied", "2026-01-01")
        self.assertTrue(database.delete_application(app_id, self.db))
        self.assertFalse(database.delete_application(app_id, self.db))
        self.assertEqual(database.view_applications(self.db), [])

    def test_sql_injection_text_is_stored_literally(self):
        self.add("x'); DROP TABLE applications;--", "Dev", "Applied", "2026-01-01")
        self.assertEqual(len(database.view_applications(self.db)), 1)

    def test_create_table_keeps_existing_records(self):
        self.add("A", "Dev", "Applied", "2026-01-01")
        database.create_table(self.db)
        self.assertEqual(len(database.view_applications(self.db)), 1)

    def test_database_error_is_wrapped(self):
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("DROP TABLE applications")
        with self.assertRaises(database.DatabaseError):
            database.view_applications(self.db)


class TestQueries(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        self.add("Google", "Intern", "Applied", "2026-01-05")
        self.add("google ", "Analyst", "INTERVIEW", "2026-01-20")
        self.add("Shopify", "Intern", "Rejected ", "2026-02-02")
        self.add("Shopify", "Intern", "Offer", "2026-03-15")
        self.add("Amazon", "Intern", "Applied", "not-a-date")

    def test_status_counts_group_case_and_whitespace(self):
        counts = dict(database.get_status_counts(self.db))
        self.assertEqual(counts, {"applied": 2, "interview": 1, "rejected": 1, "offer": 1})

    def test_company_breakdown(self):
        rows = {r[0].lower(): r for r in database.get_breakdown("company", self.db)}
        self.assertEqual(rows["shopify"], ("Shopify", 2, 0, 0, 1, 1))
        self.assertEqual(rows["google"][1:], (2, 1, 1, 0, 0))  # merged despite case/space
        self.assertEqual(len(rows), 3)

    def test_role_breakdown_ordered_by_total(self):
        rows = database.get_breakdown("role", self.db)
        self.assertEqual(rows[0][:2], ("Intern", 4))

    def test_breakdown_rejects_unknown_column(self):
        with self.assertRaises(KeyError):
            database.get_breakdown("status; DROP TABLE applications", self.db)

    def test_monthly_counts_skip_bad_dates(self):
        self.assertEqual(database.get_monthly_counts(self.db),
                         [("2026-01", 2), ("2026-02", 1), ("2026-03", 1)])

    def test_empty_database(self):
        os.remove(self.db)
        database.create_table(self.db)
        self.assertEqual(database.get_status_counts(self.db), [])
        self.assertEqual(database.get_breakdown("company", self.db), [])
        self.assertEqual(database.get_monthly_counts(self.db), [])


if __name__ == "__main__":
    unittest.main()
