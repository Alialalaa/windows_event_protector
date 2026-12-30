"""Settings shared by all parts of the project."""
from pathlib import Path

HOST = "127.0.0.1"   # localhost only: other computers cannot connect
PORT = 5000
API_URL = f"http://{HOST}:{PORT}/api/events"
DATABASE = Path(__file__).with_name("events.db")
SAMPLE_COUNT = 60    # sample events added to an empty database

SEVERITIES = ["Information", "Warning", "Error", "Critical"]
CATEGORIES = ["Authentication", "System", "Application", "Network", "Security"]
