"""Start the Windows Event Dashboard."""
from app import app
from config import HOST, PORT
from database import init_db

if __name__ == "__main__":
    init_db()  # creates events.db automatically
    print(f"Dashboard running at http://{HOST}:{PORT}")
    app.run(host=HOST, port=PORT, debug=False)
