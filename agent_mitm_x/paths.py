"""Runtime paths for source and PyInstaller-frozen executions."""

from __future__ import annotations

import sys
from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parent.parent
BUNDLE_ROOT = Path(getattr(sys, "_MEIPASS", PACKAGE_ROOT))
APP_ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else PACKAGE_ROOT
FRONTEND_DIST = BUNDLE_ROOT / "frontend" / "dist"
FIXTURE_DIR = BUNDLE_ROOT / "fixtures"
DATA_DIR = APP_ROOT / "data"
REPORTS_DIR = APP_ROOT / "reports"

