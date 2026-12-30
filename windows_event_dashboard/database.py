"""All SQLite code lives here."""
import sqlite3
from contextlib import contextmanager

from config import DATABASE, SAMPLE_COUNT
from event_generator import generate_event

FIELDS = ["event_id", "timestamp", "computer", "category",
          "severity", "description", "internal_ip", "external_ip"]


@contextmanager
def connect():
    """Open a connection, save changes on success, and always close it."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row  # lets us read columns by name
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db():
    """Create the table and add sample events if it is empty."""
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL, timestamp TEXT NOT NULL,
            computer TEXT NOT NULL, category TEXT NOT NULL,
            severity TEXT NOT NULL, description TEXT NOT NULL,
            internal_ip TEXT NOT NULL, external_ip TEXT NOT NULL)""")
        empty = db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0
    if empty:
        for _ in range(SAMPLE_COUNT):
            add_event(generate_event(days_back=7))


def add_event(event):
    """Insert one validated event and return its database id."""
    sql = (f"INSERT INTO events ({', '.join(FIELDS)}) "
           f"VALUES ({', '.join('?' * len(FIELDS))})")
    with connect() as db:
        return db.execute(sql, [event[f] for f in FIELDS]).lastrowid


def build_filter(filters):
    """Turn filters into a WHERE clause. Values are passed as ? parameters."""
    clauses, values = [], []
    for name in ("category", "severity"):
        if filters.get(name):
            clauses.append(f"{name} = ?")
            values.append(filters[name])
    if filters.get("start"):
        clauses.append("date(timestamp) >= ?")
        values.append(filters["start"])
    if filters.get("end"):
        clauses.append("date(timestamp) <= ?")
        values.append(filters["end"])
    if filters.get("q"):
        columns = ["event_id", "computer", "description", "internal_ip", "external_ip"]
        clauses.append("(" + " OR ".join(f"{c} LIKE ?" for c in columns) + ")")
        values += [f"%{filters['q']}%"] * len(columns)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    return where, values


def get_events(filters, limit=100):
    where, values = build_filter(filters)
    with connect() as db:
        rows = db.execute(f"SELECT * FROM events{where} ORDER BY timestamp DESC, id DESC LIMIT ?",
                          values + [limit])
        return [dict(row) for row in rows]


def get_event(record_id):
    with connect() as db:
        row = db.execute("SELECT * FROM events WHERE id = ?", [record_id]).fetchone()
        return dict(row) if row else None


def get_stats(filters):
    """Total, count per severity, and count per day for the matching events."""
    where, values = build_filter(filters)
    with connect() as db:
        severity = dict(db.execute(
            f"SELECT severity, COUNT(*) FROM events{where} GROUP BY severity", values).fetchall())
        timeline = db.execute(
            f"SELECT date(timestamp) AS day, COUNT(*) AS count FROM events{where} "
            "GROUP BY day ORDER BY day", values).fetchall()
    return {"total": sum(severity.values()), "severity": severity,
            "timeline": [dict(row) for row in timeline]}
