"""
main.py — Entry point for NetGuard IDS

Phase 1 / Day 5 (Friday) — UPDATED FROM DAY 2
-------------------------------------------------
Today this file gains one new responsibility: making sure the
database exists and is ready BEFORE the sniffer starts trying
to write to it. initialize_database() is safe to call every
time the app starts (it only creates tables if they don't
already exist), so this costs nothing on day 100 but prevents
a crash on day 1 if the database file doesn't exist yet.

Run this with (needs admin/root privileges, see capture/sniffer.py):
    python main.py          (Windows: run terminal as Administrator)
    sudo python3 main.py    (macOS/Linux)
"""

import config
from db.database import initialize_database
from capture.sniffer import start_capture


def print_banner():
    """Print a startup banner so we can visually confirm the app runs."""
    print("=" * 50)
    print(f"  {config.APP_NAME} — v{config.VERSION}")
    print("=" * 50)
    print(f"Data directory : {config.DATA_DIR}")
    print(f"Logs directory : {config.LOGS_DIR}")
    print(f"Database path  : {config.DB_PATH}")
    print(f"Interface      : {config.NETWORK_INTERFACE or 'auto-detect'}")
    print("=" * 50)


if __name__ == "__main__":
    print_banner()
    initialize_database()
    start_capture()
