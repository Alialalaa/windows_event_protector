"""Flask backend: web pages and JSON API."""
import ipaddress
import sqlite3
from datetime import datetime

from flask import Flask, abort, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

import database
from config import CATEGORIES, SEVERITIES

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # reject very large requests

# Only documentation-reserved networks are accepted.
DOC_NETWORKS = [ipaddress.ip_network(n) for n in
                ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]


def validate(data):
    """Return a list of problems. An empty list means the event is valid."""
    if not isinstance(data, dict):
        return ["Body must be one JSON object."]
    errors = [f"Missing field: {f}" for f in database.FIELDS if f not in data]
    if errors:
        return errors
    # type() is used because True would otherwise count as an integer
    if type(data["event_id"]) is not int or not 0 <= data["event_id"] <= 65535:
        errors.append("event_id must be an integer from 0 to 65535.")
    for field in database.FIELDS[1:]:
        value = data[field]
        if not isinstance(value, str) or not value.strip() or len(value) > 500:
            errors.append(f"{field} must be text of 1 to 500 characters.")
    if errors:
        return errors
    try:
        parsed = datetime.strptime(data["timestamp"], "%Y-%m-%d %H:%M:%S")
        data["timestamp"] = parsed.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        errors.append("timestamp must look like 2026-01-31 14:30:00.")
    if data["category"] not in CATEGORIES:
        errors.append(f"category must be one of {CATEGORIES}.")
    if data["severity"] not in SEVERITIES:
        errors.append(f"severity must be one of {SEVERITIES}.")
    for field in ("internal_ip", "external_ip"):
        try:
            address = ipaddress.ip_address(data[field])
            if not any(address in network for network in DOC_NETWORKS):
                errors.append(f"{field} must be a documentation address.")
        except ValueError:
            errors.append(f"{field} is not a valid IP address.")
    return errors


def read_filters():
    """Read search filters from the URL and check the dates."""
    filters = {k: request.args.get(k, "").strip()
               for k in ("q", "category", "severity", "start", "end")}
    for name in ("start", "end"):
        if filters[name]:
            try:
                datetime.strptime(filters[name], "%Y-%m-%d")
            except ValueError:
                abort(400, f"{name} must use the format YYYY-MM-DD.")
    return filters


@app.get("/")
def dashboard():
    return render_template("index.html", categories=CATEGORIES, severities=SEVERITIES)


@app.get("/events/<int:record_id>")
def details(record_id):
    event = database.get_event(record_id)
    if event is None:
        abort(404, "Event not found.")
    return render_template("event.html", event=event)


@app.post("/api/events")
def create_event():
    data = request.get_json(silent=True)
    errors = validate(data)
    if errors:
        return jsonify(errors=errors), 400
    return jsonify(id=database.add_event(data)), 201


@app.get("/api/events")
def list_events():
    limit = max(1, min(request.args.get("limit", 100, type=int), 500))
    return jsonify(database.get_events(read_filters(), limit))


@app.get("/api/events/<int:record_id>")
def one_event(record_id):
    event = database.get_event(record_id)
    if event is None:
        abort(404, "Event not found.")
    return jsonify(event)


@app.get("/api/stats")
def stats():
    return jsonify(database.get_stats(read_filters()))


@app.errorhandler(HTTPException)
def http_error(error):
    return jsonify(error=error.description), error.code


@app.errorhandler(sqlite3.Error)
def database_error(error):
    app.logger.error("Database error: %s", error)
    return jsonify(error="The database is unavailable. Try again."), 500
