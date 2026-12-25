"""Autonomous background daily slot scheduler for 24/7 Instagram Reels production."""

import asyncio
import zoneinfo
from datetime import datetime, timezone, time as dtime
from typing import Optional
from backend.app.config import settings
from backend.app.core.logging import logger

_scheduler_task: Optional[asyncio.Task] = None
_is_running = False


async def run_slot_pipeline(slot_index: int) -> None:
    """Trigger the autonomous pipeline for a scheduled slot (2-daily Top-Company DSA priority)."""
    logger.info(f"[AutopilotScheduler] Triggering scheduled Reel for Slot {slot_index}...")
    try:
        # 0. Prioritize Top-Company DSA Daily Automation (2 Problems/Day at 07:00 & 18:00 IST)
        try:
            from backend.app.dsa.scheduler import DSADailyScheduler
            dsa_sched = DSADailyScheduler()
            next_idx = await dsa_sched.pick_next_problem_index(slot_index)
            if next_idx is not None:
                res = await dsa_sched.execute_daily_slot(slot_index=slot_index, auto_publish=True, dry_run=False)
                logger.info(f"[AutopilotScheduler] DSA Slot {slot_index} (Problem #{next_idx}) finished: {res.get('status')}")
                return
            else:
                logger.info("[AutopilotScheduler] All 60 Season 1 DSA problems published! Ready for Season 2 (How Computers, Apps & OS Work).")
                return
        except Exception as dsa_err:
            logger.error(f"[AutopilotScheduler] DSA Slot {slot_index} aborted safely: {dsa_err}", exc_info=True)
            return

        # 1. Resolve current active niche from MongoDB or configuration
        active_niche = getattr(settings, "niche", "General / New Concept")
        custom_prompt = getattr(settings, "custom_content_prompt", "")
        
        try:
            from backend.app.core.db import AsyncMongoDB
            db = AsyncMongoDB.get_db()
            if db is not None:
                doc = await db.settings.find_one({"workspace_id": "default_workspace"})
                if doc and doc.get("niche"):
                    active_niche = doc["niche"]
                if doc and doc.get("custom_content_prompt"):
                    custom_prompt = doc["custom_content_prompt"]
        except Exception as e:
            logger.warning(f"[AutopilotScheduler] Note reading settings: {e}")

        logger.info(f"[AutopilotScheduler] Active Niche for Slot {slot_index}: '{active_niche}'")

        # 2. Dynamically brainstorm ideas for this niche using IdeaAgent
        from backend.app.agents.idea import IdeaAgent
        idea_agent = IdeaAgent()
        ideas = await idea_agent.generate_ideas(niche=active_niche, count=3)
        
        topic = f"New Concept Breakdown: {active_niche}"
        if ideas and isinstance(ideas, list) and len(ideas) > 0:
            topic = ideas[0].get("topic", topic)
        elif custom_prompt:
            topic = custom_prompt

        logger.info(f"[AutopilotScheduler] Slot {slot_index} Selected Topic: '{topic}'")

        from backend.app.pipeline.orchestrator import create_default_orchestrator
        orchestrator = create_default_orchestrator()
        result = await orchestrator.execute_full_flow(
            topic=topic,
            niche=active_niche,
            publish_immediately=True,
            slot_index=slot_index
        )
        logger.info(f"[AutopilotScheduler] Slot {slot_index} Reel finished! Status: {result.get('status')}")
    except Exception as e:
        logger.error(f"[AutopilotScheduler] Slot {slot_index} pipeline error: {e}", exc_info=True)


def is_within_slot_window(now: datetime, slot_time_str: str, window_minutes: int = 45) -> bool:
    """Check if current time is within [slot_time, slot_time + window_minutes]."""
    try:
        sh, sm = map(int, slot_time_str.split(":"))
        slot_dt = now.replace(hour=sh, minute=sm, second=0, microsecond=0)
        diff_sec = (now - slot_dt).total_seconds()
        return 0 <= diff_sec <= (window_minutes * 60)
    except Exception:
        return False


async def get_slots_published_today(now: datetime, tz: zoneinfo.ZoneInfo) -> int:
    """Check MongoDB to see how many reels/quizzes have been published today."""
    count = 0
    today_str = now.strftime("%Y-%m-%d")
    start_of_day_utc = datetime(now.year, now.month, now.day, tzinfo=tz).astimezone(datetime.now(timezone.utc).tzinfo)
    try:
        from backend.app.core.db import AsyncMongoDB
        db = AsyncMongoDB.get_db()
        if db is not None:
            # Check reels collection
            r_count = await db.reels.count_documents({
                "status": "PUBLISHED",
                "instagram_published_at": {"$gte": start_of_day_utc}
            })
            # Check posted_quizzes collection
            q_count = await db.posted_quizzes.count_documents({
                "$or": [
                    {"created_at": {"$gte": start_of_day_utc.isoformat()}},
                    {"posted_at": {"$gte": start_of_day_utc.isoformat()}},
                    {"created_at": {"$regex": f"^{today_str}"}},
                    {"posted_at": {"$regex": f"^{today_str}"}}
                ]
            })
            d_count = await db.dsa_problems.count_documents({
                "publish_status": "PUBLISHED",
                "$or": [
                    {"published_at": {"$gte": start_of_day_utc.isoformat()}},
                    {"published_at": {"$regex": f"^{today_str}"}},
                ],
            })
            count = max(r_count, q_count, d_count)
    except Exception as e:
        logger.warning(f"[AutopilotScheduler] DB check note: {e}")

    try:
        from backend.app.dsa.storage import DSAStore
        states = await DSAStore().list_states()
        local_dsa_count = sum(
            1 for s in states
            if s.publish_status == "PUBLISHED" and s.published_at and (
                s.published_at >= start_of_day_utc.isoformat() or s.published_at.startswith(today_str)
            )
        )
        count = max(count, local_dsa_count)
    except Exception:
        pass
    return count


async def scheduler_loop() -> None:
    """Loop checking every 30 seconds if current time falls into Slot 1 or Slot 2 window."""
    global _is_running
    logger.info(f"[AutopilotScheduler] Started in timezone {settings.timezone} (Slots: {settings.slot1_time}, {settings.slot2_time})")
    
    last_triggered_signature = ""
    tick_counter = 0

    while _is_running:
        try:
            tick_counter += 1
            if tick_counter % 4 == 1 and getattr(settings, "enable_comment_dm_polling", False):
                try:
                    from backend.app.dsa.comment_dm import DSACommentDMService
                    await DSACommentDMService().poll_and_reply_pdf_comments(dry_run=False)
                except Exception as dm_err:
                    logger.warning(f"[AutopilotScheduler] Comment PDF poller note: {dm_err}")

            tz = zoneinfo.ZoneInfo(settings.timezone)
            now = datetime.now(tz)
            today_str = now.strftime("%Y-%m-%d")
            current_hm = now.strftime("%H:%M")

            in_slot1 = is_within_slot_window(now, settings.slot1_time, window_minutes=45)
            in_slot2 = is_within_slot_window(now, settings.slot2_time, window_minutes=45)

            if in_slot1:
                sig = f"{today_str}_slot1"
                if sig != last_triggered_signature:
                    pub_count = await get_slots_published_today(now, tz)
                    if pub_count == 0:
                        last_triggered_signature = sig
                        logger.info(f"[AutopilotScheduler] Triggering Slot 1 Reel at {current_hm} {settings.timezone}...")
                        asyncio.create_task(run_slot_pipeline(1))

            elif in_slot2:
                sig = f"{today_str}_slot2"
                if sig != last_triggered_signature:
                    pub_count = await get_slots_published_today(now, tz)
                    if pub_count < settings.daily_reel_limit:
                        last_triggered_signature = sig
                        logger.info(f"[AutopilotScheduler] Triggering Slot 2 Reel at {current_hm} {settings.timezone}...")
                        asyncio.create_task(run_slot_pipeline(2))

        except Exception as e:
            logger.error(f"[AutopilotScheduler] Loop error: {e}", exc_info=True)

        await asyncio.sleep(30)


def start_autopilot_scheduler() -> None:
    global _scheduler_task, _is_running
    if _scheduler_task is None or _scheduler_task.done():
        _is_running = True
        _scheduler_task = asyncio.create_task(scheduler_loop())
        logger.info("[AutopilotScheduler] Scheduler daemon spawned.")


def stop_autopilot_scheduler() -> None:
    global _scheduler_task, _is_running
    _is_running = False
    if _scheduler_task and not _scheduler_task.done():
        _scheduler_task.cancel()
        logger.info("[AutopilotScheduler] Scheduler daemon cancelled.")
