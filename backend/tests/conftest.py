import os

# Tests must never touch a real database: force an in-memory SQLite engine
# before app.db is imported.
os.environ["DATABASE_URL"] = "sqlite://"
