"""
conftest.py

Runs before any test module is imported.

The API tests create and drop tables. To make sure they can never touch the
real PostgreSQL database configured in .env, we blank the database settings
here. database/connection.py then falls back to a local SQLite file.
(python-dotenv does not override variables that are already set.)
"""

import os

for name in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"):
    os.environ[name] = ""
