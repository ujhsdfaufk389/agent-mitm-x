"""Windows-friendly one-click launcher for the local Agent-MITM-X dashboard."""

from __future__ import annotations

import threading
import time
import webbrowser

import uvicorn

from agent_mitm_x.api import app


def open_dashboard() -> None:
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8765")


if __name__ == "__main__":
    threading.Thread(target=open_dashboard, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="warning")

