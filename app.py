# app.py — Climate Temperature Tracker
# ======================================
# Flask is a lightweight Python web framework. It maps URLs to Python functions
# and handles HTTP requests/responses for you.
#
# To run this app:
#   1. pip install flask
#   2. python app.py
#   3. Open http://127.0.0.1:5000 in your browser

import sqlite3                          # Python's built-in SQLite library — no install needed
from flask import Flask, render_template, request, redirect, url_for, flash

# Flask(__name__) creates your app. __name__ tells Flask where to look
# for templates and static files (relative to this file's location).
app = Flask(__name__)

# secret_key is required by Flask to securely sign session cookies and flash messages.
# In production, use a long random string and keep it secret (e.g. load from env var).
app.secret_key = "change-me-in-production"

# ── Database helpers ──────────────────────────────────────────────────────────

DATABASE = "climate.db"   # The SQLite file will be created in the same folder


def get_db():
    """
    Opens a connection to the SQLite database and returns it.

    sqlite3.connect() creates the .db file automatically if it doesn't exist yet.
    detect_types lets SQLite parse DATE columns back into Python date objects.
    row_factory = sqlite3.Row makes rows behave like dicts so we can do row['city']
    instead of row[1] — much more readable in templates.
    """
    conn = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Reads schema.sql and executes it against the database.
    Called once at startup (see the bottom of this file).

    conn.executescript() runs multiple SQL statements separated by semicolons.
    'with open(...)' is a context manager — it closes the file automatically.
    """
    with get_db() as conn:
        with open("schema.sql", "r") as f:
            conn.executescript(f.read())


# ── Routes ────────────────────────────────────────────────────────────────────
# A "route" maps a URL path to a Python function.
# The @app.route decorator is what registers the mapping.

@app.route("/")
def index():
    """
    GET /  — Home page: fetch all readings from the DB and display them.

    HTTP GET requests are read-only — the browser is just asking for data.
    We query the database, pass the results to our HTML template,
    and Flask renders the template into a full HTML response.
    """
    with get_db() as conn:
        # conn.execute() runs a SQL query.
        # ORDER BY date DESC shows the most recent readings first.
        # .fetchall() returns ALL matching rows as a list.
        readings = conn.execute(
            "SELECT id, city, temperature, date FROM readings ORDER BY date DESC"
        ).fetchall()

    # render_template() loads 'templates/index.html', fills in the variables,
    # and returns the resulting HTML string to the browser.
    return render_template("index.html", readings=readings)


@app.route("/submit", methods=["POST"])
def submit():
    """
    POST /submit  — Receive form data and save a new reading to the database.

    HTTP POST requests carry data in the request body (the form fields).
    We validate the input, insert it into SQLite, then redirect back to /.

    Why redirect instead of render? The "Post/Redirect/Get" pattern prevents
    the browser from re-submitting the form if the user refreshes the page.
    """
    # request.form is a dict-like object containing the submitted form fields.
    # .get('field_name', '') returns an empty string instead of raising an error
    # if the field is missing.
    city        = request.form.get("city", "").strip()
    temperature = request.form.get("temperature", "").strip()
    date        = request.form.get("date", "").strip()

    # ── Basic validation ──────────────────────────────────────────────────────
    # Always validate on the server side — never trust the browser alone.
    errors = []
    if not city:
        errors.append("City is required.")
    if not temperature:
        errors.append("Temperature is required.")
    else:
        try:
            # float() converts the string "23.5" to the number 23.5.
            # If it fails (e.g. user typed "abc"), we catch the ValueError.
            temperature = float(temperature)
        except ValueError:
            errors.append("Temperature must be a number.")
    if not date:
        errors.append("Date is required.")

    if errors:
        # flash() stores a one-time message in the session so the template can
        # display it. The second argument is a category (used for CSS styling).
        for error in errors:
            flash(error, "error")
        # redirect() sends the browser to a different URL (GET /).
        # url_for('index') generates the URL for the index() function — better
        # than hardcoding "/" because it stays correct if you ever change routes.
        return redirect(url_for("index"))

    # ── Insert into database ──────────────────────────────────────────────────
    with get_db() as conn:
        # Use parameterised queries (? placeholders) — NEVER format user input
        # directly into SQL strings. Parameterisation prevents SQL injection attacks.
        conn.execute(
            "INSERT INTO readings (city, temperature, date) VALUES (?, ?, ?)",
            (city, temperature, date)
        )
        # 'with get_db() as conn' uses the connection as a context manager:
        # it automatically calls conn.commit() on success, or conn.rollback()
        # on an exception — so your data is always in a consistent state.

    flash(f"Reading for {city} saved successfully!", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:reading_id>", methods=["POST"])
def delete(reading_id):
    """
    POST /delete/<id>  — Delete a reading by its primary key.

    <int:reading_id> is a URL variable. Flask extracts it from the URL and
    passes it as a Python int to this function. Using int: ensures the value
    is always a valid integer (Flask returns 404 otherwise).
    """
    with get_db() as conn:
        conn.execute("DELETE FROM readings WHERE id = ?", (reading_id,))
    flash("Reading deleted.", "success")
    return redirect(url_for("index"))


# ── Entry point ───────────────────────────────────────────────────────────────
# This block only runs when you execute `python app.py` directly.
# It does NOT run when a production server (e.g. gunicorn) imports the module.

if __name__ == "__main__":
    init_db()          # Create the table if it doesn't exist yet
    app.run(debug=True)
    # debug=True enables:
    #   • Auto-reload when you save changes to the code
    #   • An interactive error page in the browser on exceptions
    # NEVER use debug=True in production — it exposes your source code.