"""Create synthetic (fake) Windows-style events. No real logs are read."""
import argparse
import json
import random
from datetime import datetime, timedelta

# (event id, category, severity, description)
TEMPLATES = [
    (4624, "Authentication", "Information", "An account was successfully logged on."),
    (4625, "Authentication", "Warning", "An account failed to log on."),
    (4740, "Authentication", "Error", "A user account was locked out."),
    (6005, "System", "Information", "The Event Log service was started."),
    (41, "System", "Critical", "The system rebooted without cleanly shutting down."),
    (7031, "System", "Error", "A service terminated unexpectedly."),
    (1000, "Application", "Error", "An application stopped working."),
    (1001, "Application", "Information", "Windows Error Reporting recorded a fault."),
    (1014, "Network", "Warning", "Name resolution for a host name timed out."),
    (5156, "Network", "Information", "The filtering platform permitted a connection."),
    (4720, "Security", "Warning", "A user account was created."),
    (1102, "Security", "Critical", "The audit log was cleared."),
]
COMPUTERS = ["LAB-PC-01", "LAB-PC-02", "LAB-SRV-01", "LAB-LAPTOP-03"]


def generate_event(days_back=0):
    """Return one event. days_back > 0 spreads timestamps over past days."""
    event_id, category, severity, description = random.choice(TEMPLATES)
    offset = timedelta(seconds=random.randint(0, days_back * 86400))
    return {
        "event_id": event_id,
        "timestamp": (datetime.now() - offset).strftime("%Y-%m-%d %H:%M:%S"),
        "computer": random.choice(COMPUTERS),
        "category": category,
        "severity": severity,
        "description": description,
        # Both ranges are reserved for documentation (RFC 5737).
        "internal_ip": f"192.0.2.{random.randint(1, 254)}",
        "external_ip": f"{random.choice(['198.51.100', '203.0.113'])}.{random.randint(1, 254)}",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Print synthetic events as JSON.")
    parser.add_argument("--count", type=int, default=5, help="number of events")
    args = parser.parse_args()
    print(json.dumps([generate_event() for _ in range(args.count)], indent=2))
