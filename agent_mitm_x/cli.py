from __future__ import annotations

import argparse
from pathlib import Path

from .runner import SCENARIOS, run


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the offline Agent-MITM-X synthetic CI lab.")
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="run one or all preconfigured synthetic scenarios")
    run_parser.add_argument("--scenario", choices=[*sorted(SCENARIOS), "all"], default="all")
    run_parser.add_argument("--out", type=Path, default=Path("reports"), help="report output directory")
    gui_parser = sub.add_parser("gui", help="start the local research dashboard")
    gui_parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.command == "gui":
        if not 1024 <= args.port <= 65535:
            parser.error("--port must be between 1024 and 65535")
        try:
            import uvicorn
        except ImportError:
            parser.error("FastAPI server dependency missing; install requirements.txt first")
        print(f"Agent-MITM-X dashboard: http://127.0.0.1:{args.port}")
        uvicorn.run("agent_mitm_x.api:app", host="127.0.0.1", port=args.port, log_level="info")
        return 0
    scenarios = sorted(SCENARIOS) if args.scenario == "all" else [args.scenario]
    results = run(scenarios, args.out)
    for row in results:
        print(f"{row['scenario_id']}: {row['outcome_label']} ({row['integrity_result']})")
    print(f"Reports written to: {args.out.resolve()}")
    return 0
