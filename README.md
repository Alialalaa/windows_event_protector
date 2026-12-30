# Windows Event Dashboard

A local web dashboard that displays **synthetic** Windows-style events. It is a university project: it never reads real system logs or private information.

![Dashboard overview with filters, counters, timeline and events table](screenshots/01-overview.png)

## Contents
- [Requirements](#requirements)
- [Installation](#installation)
- [Running the application](#running-the-application)
- [Using the dashboard](#using-the-dashboard)
- [API](#api)
- [Troubleshooting](#troubleshooting)
- [Project structure](#project-structure)
- [Limitations](#limitations)

## Requirements
- Python 3.10 or newer
- A web browser
- An internet connection for installing the packages (Flask and Requests)

## Installation
These steps are for Windows, using Command Prompt.

1. Install Python from python.org and tick **Add python.exe to PATH**.
2. Extract the project ZIP and open the `windows_event_dashboard` folder.
3. Type `cmd` in the folder's address bar, press Enter, then run:

```bat
py -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
```

## Running the application

### 1. Start the server
```bat
venv\Scripts\activate.bat
python main.py
```
You should see `Dashboard running at http://127.0.0.1:5000`. Open that address in your browser and keep the terminal open.

On the first run, the app creates `events.db` with 60 sample events spread over the past week.

### 2. Send new events (optional)
Open a second terminal in the same folder:
```bat
venv\Scripts\activate.bat
python sender.py --count 20 --delay 1
```

| Option | Meaning | Default |
|---|---|---|
| `--count` | Number of events to send | 10 |
| `--delay` | Seconds between events | 1 |

Each event is reported as it is sent:
```
[1/20] sent Warning: Name resolution for a host name timed out.
[2/20] sent Information: The filtering platform permitted a connection.
[3/20] sent Critical: The audit log was cleared.
```

The dashboard refreshes every 10 seconds, so there is no need to reload the page. Here the total has grown from 60 to 80:

![Dashboard after sending 20 events](screenshots/02-after-sending.png)

To print events as JSON without sending them:
```bat
python event_generator.py --count 3
```

### 3. Stop and reset
Press `Ctrl+C` in the server terminal to stop. To reset the data, stop the server and delete `events.db`.

## Using the dashboard
The page has counters (total and per severity), a chart of events per day, and a table of up to 100 of the latest events. The counters and chart include **all** matching events, not only those in the table. The sidebar links jump to each section.

### Filter by severity, category or date
Choose a value under **Severity** or **Category**, or set the **From** and **To** dates (both inclusive). The counters, chart and table update immediately.

![Events filtered to Critical severity](screenshots/03-filter-severity.png)

### Search
The **Search** box matches part of an event ID, computer name, description or IP address. You can combine it with the other filters. This example shows authentication events on `LAB-SRV-01`:

![Search for LAB-SRV-01 in the Authentication category](screenshots/04-search.png)

The chart only lists days that have matching events, so dates can be skipped.

If nothing matches, the table says so. Click **Clear filters** to see everything again.

![No matching events message](screenshots/05-no-results.png)

### View one event
Click a blue number in the **Event ID** column to see all its details, including the simulated IP addresses. Click **Back to events** to return.

![Details page for one event](screenshots/06-event-details.png)

### Narrow screens
In a narrow browser window, the sidebar moves to the top and the controls wrap.

<img src="screenshots/07-narrow.png" alt="Dashboard in a narrow window" width="300">

## API

| Method | URL | Purpose |
|---|---|---|
| POST | `/api/events` | Add one event (201, or 400 with errors) |
| GET | `/api/events` | List events (`q`, `category`, `severity`, `start`, `end`, `limit`) |
| GET | `/api/events/<id>` | Get one event |
| GET | `/api/stats` | Total, severity counts and daily timeline (same filters) |

`limit` defaults to 100 and can be at most 500. Dates use `YYYY-MM-DD`.

Example request body for `POST /api/events`:
```json
{
  "event_id": 1001,
  "timestamp": "2026-12-30 14:58:15",
  "computer": "LAB-PC-02",
  "category": "Application",
  "severity": "Information",
  "description": "Windows Error Reporting recorded a fault.",
  "internal_ip": "192.0.2.213",
  "external_ip": "203.0.113.151"
}
```

All fields are required:
- `event_id` is an integer from 0 to 65535. Text fields hold 1 to 500 characters.
- `category` is `Authentication`, `System`, `Application`, `Network` or `Security`.
- `severity` is `Information`, `Warning`, `Error` or `Critical`.
- IP addresses must be in `192.0.2.0/24`, `198.51.100.0/24` or `203.0.113.0/24`, which are reserved for documentation.

## Troubleshooting

| Problem | What to try |
|---|---|
| `py` is not recognized | Reinstall Python with the PATH option ticked, or use `python` |
| `No module named 'flask'` | Activate the virtual environment, then run `pip install -r requirements.txt` |
| `Could not send the event` | Start the server with `python main.py` first |
| Port 5000 is already in use | Change `PORT` in `config.py` and restart |

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point: creates the database and starts the server |
| `config.py` | Host, port, database path, categories and severities |
| `app.py` | Pages, API routes, validation and error handling |
| `database.py` | All SQLite operations |
| `event_generator.py` | Builds random synthetic events |
| `sender.py` | Sends events to the API |
| `templates/` | HTML pages |
| `static/` | Styles, dashboard script and a local copy of Chart.js 4.4.1 |

Data flow: `event_generator.py` → `sender.py` → `app.py` → `database.py` (SQLite) → dashboard

## Limitations
- There is no login.
- It uses Flask's development server and is meant for local study only.

---
*Screenshots were captured from the running application in Chromium on Linux. Fonts and date fields may look slightly different on Windows.*
