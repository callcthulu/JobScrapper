from contextlib import closing

import pyodbc as db


class MSDBConnector:

    def __init__(self):
        self.sql = ''
        self.path = ''
        self.conString = ''

    def setPath(self, path):
        self.path = path
        with open(self.path) as file:
            self.conString = file.read()

    def setSQL(self, sql):
        self.sql = sql

    def connect(self, get=None):
        if not get:
            # Existing callers execute one statement without parameters.
            return self.execute_rows([()])
        with closing(db.connect(self.conString)) as connection:
            return list(connection.cursor().execute(self.sql))

    def execute_rows(self, rows):
        """Reuse the connection, preserving the original per-row commit boundary."""
        with closing(db.connect(self.conString)) as connection:
            cursor = connection.cursor()
            for params in rows:
                cursor.execute(self.sql, *params)
                connection.commit()
                print("executed")
