import unittest
from unittest.mock import call, patch

from MSDBConnector import MSDBConnector


class WriterTests(unittest.TestCase):
    def setUp(self):
        driver = patch("MSDBConnector.db.connect")
        self.addCleanup(driver.stop)
        self.open = driver.start()
        self.connection = self.open.return_value
        self.cursor = self.connection.cursor.return_value
        self.writer = MSDBConnector()
        self.writer.setSQL("INSERT INTO sample VALUES (?, ?)")

    def test_batch_uses_one_connection_and_commits_each_bound_row(self):
        rows = [("one", "O'Neil"), ("two", "Łódź")]
        self.writer.execute_rows(iter(rows))
        self.open.assert_called_once()
        self.connection.cursor.assert_called_once()
        self.assertEqual(self.cursor.execute.call_args_list, [call(self.writer.sql, *r) for r in rows])
        self.assertEqual(self.connection.commit.call_count, 2)
        self.connection.close.assert_called_once()

    def test_error_stops_after_the_last_committed_row_and_closes(self):
        self.cursor.execute.side_effect = [None, RuntimeError("insert failed")]
        with self.assertRaisesRegex(RuntimeError, "insert failed"):
            self.writer.execute_rows([("one", "a"), ("two", "b"), ("three", "c")])
        self.assertEqual(self.cursor.execute.call_count, 2)
        self.connection.commit.assert_called_once()
        self.connection.close.assert_called_once()

    def test_existing_read_materializes_results_before_closing(self):
        self.writer.setSQL("SELECT value FROM sample")
        self.cursor.execute.return_value = iter([(1,), (2,)])
        self.assertEqual(self.writer.connect(get=1), [(1,), (2,)])
        self.connection.commit.assert_not_called()
        self.connection.close.assert_called_once()

    def test_existing_single_statement_write(self):
        self.writer.setSQL("INSERT INTO sample VALUES ('x', 'y')")
        self.writer.connect()
        self.cursor.execute.assert_called_once_with(self.writer.sql)
        self.connection.commit.assert_called_once()
        self.connection.close.assert_called_once()
