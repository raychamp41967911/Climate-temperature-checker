-- schema.sql
-- This file defines the structure of our SQLite database.
-- Run it once to set up the database: sqlite3 climate.db < schema.sql
-- Or Flask will run it automatically via init_db() in app.py.

-- CREATE TABLE IF NOT EXISTS: creates the table only if it doesn't already exist.
-- This is safe to run multiple times without errors.
CREATE TABLE IF NOT EXISTS readings (

    -- INTEGER PRIMARY KEY: SQLite auto-increments this as a unique ID for each row.
    -- It's good practice to always have a primary key.
    id          INTEGER PRIMARY KEY AUTOINCREMENT,

    -- TEXT NOT NULL: stores a string; NOT NULL means this field is required.
    city        TEXT NOT NULL, 

    -- REAL: SQLite's type for floating-point numbers (e.g. 23.5 degrees).
    -- NOT NULL ensures every reading must have a temperature.
    temperature REAL NOT NULL,

    -- DATE stored as TEXT in SQLite (SQLite has no native DATE type).
    -- We'll store it in 'YYYY-MM-DD' format for easy sorting.
    -- DEFAULT (DATE('now')) automatically fills today's date if none is provided.
    date        TEXT NOT NULL DEFAULT (DATE('now'))
);