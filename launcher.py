"""
MyStore - Launcher Script
This file is the entry point used by PyInstaller to build the executable.
Run this file directly for development, or build with: pyinstaller mystore.spec
"""

import sys
import os
import threading
import webbrowser
import time
import shutil
from pathlib import Path


def get_frozen_base() -> Path:
    """Returns the _MEIPASS directory when frozen, or the project root in dev."""
    if getattr(sys, 'frozen', False):
        return Path(sys._MEIPASS)
    return Path(__file__).parent


def get_data_dir() -> Path:
    """
    Returns a writable directory for user data (DB, logs).
    - Frozen (Windows): C:/Users/<name>/AppData/Roaming/MyStore/
    - Dev: project root
    """
    if getattr(sys, 'frozen', False):
        appdata = os.environ.get('APPDATA') or os.path.expanduser('~')
        data_dir = Path(appdata) / 'MyStore'
    else:
        data_dir = Path(__file__).parent

    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def setup() -> tuple[Path, Path]:
    """Set up environment variables and paths before Django loads."""
    base = get_frozen_base()
    data_dir = get_data_dir()

    # Make the bundled project importable
    if str(base) not in sys.path:
        sys.path.insert(0, str(base))

    # Tell Django which settings to use
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mystoreproject.settings')

    # Copy the bundled DB to the writable AppData folder on first run
    bundled_db = base / 'db.sqlite3'
    target_db = data_dir / 'db.sqlite3'

    if not target_db.exists():
        if bundled_db.exists():
            shutil.copy2(str(bundled_db), str(target_db))
            print(f"[MyStore] Database created at: {target_db}")
        else:
            print(f"[MyStore] Warning: No database found at {bundled_db}")

    # Tell settings.py where the writable DB is
    os.environ['MYSTORE_DB_PATH'] = str(target_db)

    return base, data_dir


def open_browser():
    """Wait for the server to start, then open the browser."""
    time.sleep(2.5)
    webbrowser.open('http://127.0.0.1:8000/')


def main():
    print("=" * 50)
    print("       MyStore Fashion App")
    print("=" * 50)
    print()

    base, data_dir = setup()

    print(f"[MyStore] App base  : {base}")
    print(f"[MyStore] Data dir  : {data_dir}")
    print(f"[MyStore] Database  : {os.environ['MYSTORE_DB_PATH']}")
    print()
    print("[MyStore] Starting server at http://127.0.0.1:8000/")
    print("[MyStore] The browser will open automatically...")
    print("[MyStore] Close this window to stop the server.")
    print()

    # Open the browser in the background after the server is ready
    threading.Thread(target=open_browser, daemon=True).start()

    # Start Django
    from django.core.management import execute_from_command_line
    execute_from_command_line(['manage.py', 'runserver', '--noreload'])


if __name__ == '__main__':
    main()
