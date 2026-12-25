"""Automated 2-Daily Top-Company DSA Reels Scheduler (07:00 IST Morning & 18:00 IST Evening)."""

import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from backend.app.agents.instagram import InstagramAgent
from backend.app.config import settings
from backend.app.core.logging import logger
from backend.app.dsa.alerts import VoicePoolExhaustedError
from backend.app.dsa.curriculum import get_dsa_problem
from backend.app.dsa.pdf_generator import generate_master_dsa_pdf, generate_single_problem_pdf
from backend.app.dsa.storage import DSAStore
from backend.app.dsa.validator import verify_post_render, verify_pre_render
from backend.app.dsa.video_engine import render_dsa_reel
from backend.app.providers.instagram.instagram_client import InstagramClient


class DSADailyScheduler:
    """Orchestrates daily 07:00 & 18:00 IST DSA Reel generation, 3x/2x validation, and IG publish."""

    def __init__(self, store: Optional[DSAStore] = None) -> None:
        self.store = store or DSAStore()

    async def pick_next_problem_index(self, slot_index: int) -> Optional[int]:
        """Select the next unpublished DSA problem with zero duplicate LeetCode numbers."""
        states = await self.store.list_states()
        published_lc = {s.leetcode_number for s in states if s.publish_status == "PUBLISHED"}
        # First prefer matching slot parity (slot 1 = morning, slot 2 = evening), then any remaining
        preferred = [
            s for s in states
            if s.publish_status != "PUBLISHED"
            and s.slot_number == slot_index
            and s.leetcode_number not in published_lc
        ]
        if preferred:
            return preferred[0].problem_index
        remaining = [
            s for s in states
            if s.publish_status != "PUBLISHED" and s.leetcode_number not in published_lc
        ]
        return remaining[0].problem_index if remaining else None

    async def execute_daily_slot(
        self,
        slot_index: int,
        auto_publish: bool = True,
        dry_run: bool = False,
        problem_index_override: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Generate, strictly verify (3x pre + 2x post), and publish the daily DSA slot."""
        idx = problem_index_override or await self.pick_next_problem_index(slot_index)
        if idx is None:
            logger.info(f"[DSAScheduler] Slot {slot_index}: All DSA problems are already published.")
            return {"status": "NO_PENDING_PROBLEMS", "slot_index": slot_index}

        pkg = get_dsa_problem(idx)
        st = await self.store.get_state(idx)
        all_states = await self.store.list_states()
        already_pub_same_lc = any(
            s.publish_status == "PUBLISHED" and s.leetcode_number == pkg.leetcode_number
            for s in all_states
        )
        if (st.publish_status == "PUBLISHED" or already_pub_same_lc) and not dry_run:
            return {
                "status": "SKIPPED_DUPLICATE_QUESTION",
                "problem_index": idx,
                "leetcode_number": pkg.leetcode_number,
                "instagram_url": st.instagram_url,
            }

        logger.info(f"[DSAScheduler] Slot {slot_index}: Starting Problem #{idx} ({pkg.title})")
        try:
            res = await render_dsa_reel(
                problem_index=idx,
                base_dir=self.store.root,
                reuse_cached_audio=True,
                strict_voice_pool=True,
                verify_passes_pre=3,
                verify_passes_post=3,
            )
            await self.store.upsert_state(
                idx,
                {
                    "video_status": "GENERATED",
                    "video_path": res["video_path"],
                    "subtitle_path": res["subtitle_path"],
                    "preview_keyframe_path": res["anchor_keyframe_path"],
                    "h3_prompts_path": res["h3_prompts_path"],
                    "duration_seconds": float(res["duration_seconds"]),
                    "tts_source": ", ".join(res["tts_sources"]),
                    "pre_verified": True,
                    "post_verified": True,
                    "verification_report": res.get("verification_report"),
                    "approved_for_publish": bool(auto_publish),
                    "publish_status": "APPROVED" if auto_publish else "DRAFT",
                    "last_error": None,
                },
            )
        except VoicePoolExhaustedError as exc:
            await self.store.upsert_state(
                idx,
                {
                    "video_status": "FAILED",
                    "publish_status": "FAILED",
                    "last_error": f"VOICE_POOL_EXHAUSTED: {exc}",
                },
            )
            logger.error(f"[DSAScheduler] Halted Slot {slot_index} (Problem #{idx}) — Voice pool exhausted: {exc}")
            return {
                "status": "ABORTED_VOICE_EXHAUSTED",
                "problem_index": idx,
                "error": str(exc),
                "email_alert_triggered": True,
            }
        except Exception as exc:
            await self.store.upsert_state(
                idx,
                {
                    "video_status": "FAILED",
                    "pre_verified": False,
                    "post_verified": False,
                    "last_error": str(exc),
                },
            )
            logger.error(f"[DSAScheduler] Verification/Render failed for Problem #{idx}: {exc}")
            return {"status": "FAILED_VERIFICATION", "problem_index": idx, "error": str(exc)}

        if not auto_publish:
            return {"status": "GENERATED_AWAITING_APPROVAL", "problem_index": idx, "video_path": res["video_path"]}

        # Final pre-publish double verification right before Instagram upload
        verify_pre_render(pkg, passes=2)
        await verify_post_render(pkg, res, passes=1, base_dir=self.store.root)

        # Keep single & master DSA PDFs synchronized cleanly
        try:
            await asyncio.to_thread(generate_single_problem_pdf, idx, self.store.root)
            await asyncio.to_thread(generate_master_dsa_pdf, None, self.store.root)
        except Exception as pdf_exc:
            logger.warning(f"[DSAScheduler] PDF refresh note: {pdf_exc}")

        if dry_run:
            return {
                "status": "DRY_RUN_VERIFIED",
                "problem_index": idx,
                "video_path": res["video_path"],
                "caption": pkg.instagram_caption,
            }

        client = InstagramClient(
            access_token=settings.effective_instagram_token,
            ig_user_id=settings.effective_instagram_account_id,
        )
        agent = InstagramAgent(client)
        pub = await agent.publish_reel(video_filepath=res["video_path"], caption=pkg.instagram_caption)
        updated = await self.store.upsert_state(
            idx,
            {
                "publish_status": "PUBLISHED",
                "instagram_media_id": pub["instagram_media_id"],
                "instagram_url": pub["instagram_url"],
                "published_at": datetime.now(timezone.utc).isoformat(),
                "last_error": None,
            },
        )
        logger.info(f"[DSAScheduler] Slot {slot_index}: Published Problem #{idx} -> {updated.instagram_url}")
        return {"status": "PUBLISHED", "problem_index": idx, "state": updated.model_dump()}
