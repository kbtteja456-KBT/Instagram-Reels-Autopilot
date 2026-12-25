"""Standalone CLI runner for GitHub Actions (7 GB RAM) daily DSA Reel generation & publishing.

Usage:
    python scripts/run_dsa_slot.py --slot 1
    python scripts/run_dsa_slot.py --slot 2 --problem 2
    python scripts/run_dsa_slot.py --slot 1 --dry-run
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.core.db import AsyncMongoDB
from backend.app.core.logging import logger
from backend.app.dsa.scheduler import DSADailyScheduler


async def main() -> int:
    parser = argparse.ArgumentParser(description="Run a daily Top-Company DSA Reel slot.")
    parser.add_argument("--slot", type=int, choices=[1, 2], default=1, help="1 (07:00 IST) or 2 (18:00 IST)")
    parser.add_argument("--problem", type=int, default=None, help="Optional explicit problem_index override")
    parser.add_argument("--dry-run", action="store_true", help="Render & verify without publishing to Instagram")
    args = parser.parse_args()

    await AsyncMongoDB.connect()
    try:
        scheduler = DSADailyScheduler()
        result = await scheduler.execute_daily_slot(
            slot_index=args.slot,
            auto_publish=True,
            dry_run=args.dry_run,
            problem_index_override=args.problem,
        )
        print("=== DSA_SLOT_RESULT ===")
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))

        status = str(result.get("status", ""))
        if status in ("PUBLISHED", "DRY_RUN_VERIFIED", "SKIPPED_DUPLICATE_QUESTION", "NO_PENDING_PROBLEMS"):
            return 0
        logger.error(f"[run_dsa_slot] Non-success status: {status}")
        return 1
    finally:
        await AsyncMongoDB.disconnect()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
