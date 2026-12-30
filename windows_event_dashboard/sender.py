"""Send generated events to the local API with HTTP POST."""
import argparse
import time

import requests

from config import API_URL
from event_generator import generate_event


def send_events(count=10, delay=1.0):
    """Send `count` events, waiting `delay` seconds between them."""
    session = requests.Session()
    session.trust_env = False  # never route localhost traffic through a proxy
    for number in range(1, count + 1):
        event = generate_event()
        try:
            response = session.post(API_URL, json=event, timeout=5)
            response.raise_for_status()
        except requests.RequestException as error:
            print(f"Could not send the event: {error}")
            print("Check that the server is running: python main.py")
            return
        print(f"[{number}/{count}] sent {event['severity']}: {event['description']}")
        time.sleep(delay)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send synthetic events.")
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between events")
    args = parser.parse_args()
    send_events(max(args.count, 0), max(args.delay, 0))
