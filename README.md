# JobScrapper

This legacy Python project converts job listings into a pandas table and writes its 13 fields to SQL Server. The entry script `Selenium.py` has top-level file and database operations. Importing it can overwrite a tracked CSV and write to a database. Keep real listings and connection settings outside Git.

The writer binds each row as query parameters on one connection per nonempty import. It still commits after every successful row. If a later insert fails, prior commits remain. Check which rows were saved before retrying.

For an offline check, install `pyodbc` in a clean Python environment and run `python -m unittest test_db_writer`. These tests use a simulated driver and require no database or browser. The legacy environment already tracked in the repository is unnecessary.
