"""
database.py
------------
SQLite database setup and helper functions for the Engineering Admission
Score Calculator. One table per engineering school, plus shared visitor
metadata columns on every table.
"""

import sqlite3
from contextlib import contextmanager

DB_PATH = "admissions.db"

# Shared columns that appear on every calculation table (visitor / device
# tracking). These are prepended to every school-specific schema below.
COMMON_COLUMNS = """
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    datetime TEXT NOT NULL,
    visitor_uuid TEXT NOT NULL,
    ip_address TEXT,
    user_agent TEXT,
    browser TEXT,
    operating_system TEXT,
    language TEXT,
    device_type TEXT,
"""

# School-specific schemas. Numeric averages/scores use REAL; ranks,
# effectifs, and year fields use INTEGER as specified.
SCHOOL_SCHEMAS = {
    "fst_calculations": """
        mb REAL,
        m1 REAL,
        m2 REAL,
        m3 REAL,
        r1 INTEGER,
        effectif1 INTEGER,
        r2 INTEGER,
        effectif2 INTEGER,
        calculated_score REAL
    """,
    "issat_calculations": """
        mb REAL,
        m1 REAL,
        m2 REAL,
        m3 REAL,
        calculated_score REAL
    """,
    "insat_calculations": """
        mb REAL,
        birth_year INTEGER,
        m1 REAL,
        m2 REAL,
        m3 REAL,
        rank1 INTEGER,
        effectif1 INTEGER,
        rank2 INTEGER,
        effectif2 INTEGER,
        rank3 INTEGER,
        effectif3 INTEGER,
        mg REAL,
        m_value REAL,
        r1 REAL,
        r2 REAL,
        r3 REAL,
        r_average REAL,
        b1 REAL,
        b2 REAL,
        calculated_score REAL
    """,
}


@contextmanager
def get_db():
    """Context-managed SQLite connection with row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Create every school table if it does not already exist."""
    with get_db() as conn:
        for table_name, specific_columns in SCHOOL_SCHEMAS.items():
            ddl = f"CREATE TABLE IF NOT EXISTS {table_name} ({COMMON_COLUMNS} {specific_columns})"
            conn.execute(ddl)


def insert_calculation(table_name: str, data: dict) -> int:
    """Insert a row into the given school table. Returns the new row id."""
    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    with get_db() as conn:
        cursor = conn.execute(sql, list(data.values()))
        return cursor.lastrowid
