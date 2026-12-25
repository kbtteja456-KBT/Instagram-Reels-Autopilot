"""FastAPI routes for the Top-Company DSA Daily Automation Platform (2 Problems/Day)."""

import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel

from backend.app.agents.instagram import InstagramAgent
from backend.app.config import settings
from backend.app.core.auth import get_optional_current_user
from backend.app.dsa.alerts import VoicePoolExhaustedError
from backend.app.dsa.comment_dm import DSACommentDMService
from backend.app.dsa.curriculum import get_all_dsa_problems, get_dsa_problem
from backend.app.dsa.pdf_generator import generate_master_dsa_pdf, generate_single_problem_pdf
from backend.app.dsa.scheduler import DSADailyScheduler
from backend.app.dsa.storage import DSAStore
from backend.app.dsa.validator import verify_post_render, verify_pre_render
from backend.app.dsa.video_engine import render_dsa_reel
from backend.app.providers.instagram.instagram_client import InstagramClient

router = APIRouter(prefix="/dsa", tags=["dsa_series"])


class ApproveDSARequest(BaseModel):
    approved: bool = True


class PublishDSARequest(BaseModel):
    dry_run: bool = True
    force_bypass_approval: bool = False


@router.get("/problems")
async def list_dsa_problems(user: Dict[str, Any] = Depends(get_optional_current_user)) -> List[Dict[str, Any]]:
    store = DSAStore()
    states = {s.problem_index: s for s in await store.list_states()}
    out = []
    for pkg in get_all_dsa_problems():
        st = states[pkg.problem_index]
        out.append({
            **st.model_dump(),
            "leetcode_url": pkg.leetcode_url,
            "difficulty": pkg.difficulty,
            "pattern": pkg.pattern,
            "time_complexity": pkg.time_complexity,
            "space_complexity": pkg.space_complexity,
            "challenge_question": pkg.challenge_question,
            "h3_clips_count": len(pkg.h3_prompts),
        })
    return out


@router.get("/problems/{problem_index}")
async def get_dsa_detail(problem_index: int, user: Dict[str, Any] = Depends(get_optional_current_user)) -> Dict[str, Any]:
    store = DSAStore()
    try:
        pkg = get_dsa_problem(problem_index)
        st = await store.get_state(problem_index)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"DSA problem #{problem_index} not found.")
    return {"package": pkg.model_dump(), "state": st.model_dump()}


@router.post("/problems/{problem_index}/render")
async def render_dsa_problem_video(
    problem_index: int,
    background_tasks: BackgroundTasks,
    sync: bool = Query(False),
    user: Dict[str, Any] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    store = DSAStore()

    async def _run() -> Dict[str, Any]:
        try:
            res = await render_dsa_reel(problem_index, base_dir=store.root)
            await store.upsert_state(
                problem_index,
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
                    "last_error": None,
                },
            )
            return res
        except (VoicePoolExhaustedError, Exception) as exc:
            await store.upsert_state(
                problem_index,
                {
                    "video_status": "FAILED",
                    "pre_verified": False,
                    "post_verified": False,
                    "last_error": str(exc),
                },
            )
            if sync:
                raise HTTPException(status_code=503 if isinstance(exc, VoicePoolExhaustedError) else 422, detail=str(exc))
            return {"status": "FAILED", "error": str(exc)}

    if sync:
        return await _run()
    background_tasks.add_task(_run)
    return {"status": "ACCEPTED", "message": f"DSA Problem #{problem_index} render queued."}


@router.post("/problems/{problem_index}/approve")
async def approve_dsa_problem(
    problem_index: int,
    req: ApproveDSARequest,
    user: Dict[str, Any] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    store = DSAStore()
    st = await store.upsert_state(
        problem_index,
        {"approved_for_publish": req.approved, "publish_status": "APPROVED" if req.approved else "DRAFT"},
    )
    return st.model_dump()


@router.post("/problems/{problem_index}/publish")
async def publish_dsa_problem(
    problem_index: int,
    req: PublishDSARequest,
    user: Dict[str, Any] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    store = DSAStore()
    st = await store.get_state(problem_index)
    pkg = get_dsa_problem(problem_index)

    if not st.video_path or not Path(st.video_path).exists():
        raise HTTPException(status_code=400, detail="Render DSA video before publishing.")
    if not st.approved_for_publish and not req.force_bypass_approval:
        return {"status": "AWAITING_APPROVAL", "problem_index": problem_index}

    # Final 2x pre + 1x post safety check before live IG push
    verify_pre_render(pkg, passes=2)
    await verify_post_render(
        pkg,
        {"video_path": st.video_path, "subtitle_path": st.subtitle_path},
        passes=1,
        base_dir=store.root,
    )

    if req.dry_run:
        return {"status": "DRY_RUN_READY", "problem_index": problem_index, "video_path": st.video_path, "caption": pkg.instagram_caption}

    client = InstagramClient(access_token=settings.effective_instagram_token, ig_user_id=settings.effective_instagram_account_id)
    agent = InstagramAgent(client)
    pub = await agent.publish_reel(video_filepath=st.video_path, caption=pkg.instagram_caption)
    updated = await store.upsert_state(
        problem_index,
        {
            "publish_status": "PUBLISHED",
            "instagram_media_id": pub["instagram_media_id"],
            "instagram_url": pub["instagram_url"],
            "published_at": datetime.now(timezone.utc).isoformat(),
            "last_error": None,
        },
    )
    return {"status": "PUBLISHED", "state": updated.model_dump()}


@router.post("/scheduler/run-slot/{slot_index}")
async def trigger_dsa_slot(
    slot_index: int,
    dry_run: bool = Query(False),
    user: Dict[str, Any] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    if slot_index not in (1, 2):
        raise HTTPException(status_code=400, detail="slot_index must be 1 (07:00 IST) or 2 (18:00 IST).")
    scheduler = DSADailyScheduler()
    return await scheduler.execute_daily_slot(slot_index=slot_index, auto_publish=True, dry_run=dry_run)


@router.get("/videos/{problem_index}/stream")
async def stream_dsa_video(problem_index: int):
    store = DSAStore()
    st = await store.get_state(problem_index)
    if not st.video_path or not Path(st.video_path).exists():
        raise HTTPException(status_code=404, detail="DSA video not rendered yet.")
    return FileResponse(path=st.video_path, media_type="video/mp4", filename=Path(st.video_path).name)


@router.get("/pdf/latest")
async def download_master_dsa_pdf():
    """Public endpoint delivering the complete Top-Company DSA Handbook PDF (questions, answers, LeetCode links)."""
    store = DSAStore()
    master_pdf = store.root / "pdfs" / "Top_Company_DSA_All_Questions_Python.pdf"
    if not master_pdf.exists():
        master_pdf = await asyncio.to_thread(generate_master_dsa_pdf, None, store.root)
    return FileResponse(path=str(master_pdf), media_type="application/pdf", filename=master_pdf.name)


@router.get("/pdf/{problem_index}")
async def download_single_dsa_pdf(problem_index: int):
    """Public endpoint delivering a single problem's detailed PDF with optimal Python answer & LeetCode URL."""
    try:
        pkg = get_dsa_problem(problem_index)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"DSA problem #{problem_index} not found.")
    store = DSAStore()
    pdf_path = store.root / "pdfs" / f"DSA_Problem_{pkg.problem_index:02d}_LC{pkg.leetcode_number}.pdf"
    if not pdf_path.exists():
        pdf_path = await asyncio.to_thread(generate_single_problem_pdf, problem_index, store.root)
    return FileResponse(path=str(pdf_path), media_type="application/pdf", filename=pdf_path.name)


@router.post("/pdf/rebuild")
async def rebuild_dsa_pdfs(user: Dict[str, Any] = Depends(get_optional_current_user)) -> Dict[str, Any]:
    store = DSAStore()
    master_pdf = await asyncio.to_thread(generate_master_dsa_pdf, None, store.root)
    return {"status": "GENERATED", "path": str(master_pdf), "size_bytes": master_pdf.stat().st_size}


@router.get("/webhook/instagram")
async def verify_instagram_webhook(
    hub_mode: str = Query("", alias="hub.mode"),
    hub_verify_token: str = Query("", alias="hub.verify_token"),
    hub_challenge: str = Query("", alias="hub.challenge"),
):
    """Meta Graph API Webhook verification challenge."""
    if hub_mode == "subscribe" and hub_verify_token == settings.meta_webhook_verify_token:
        return PlainTextResponse(content=hub_challenge, status_code=200)
    raise HTTPException(status_code=403, detail="Webhook verify token mismatch.")


@router.post("/webhook/instagram")
async def receive_instagram_webhook(request: Request) -> Dict[str, Any]:
    """Receive real-time Meta Instagram comments webhook and send automated PDF DM."""
    body = await request.json()
    dm_svc = DSACommentDMService()
    handled: List[Dict[str, Any]] = []

    for entry in body.get("entry", []):
        for ch in entry.get("changes", []):
            if ch.get("field") != "comments":
                continue
            val = ch.get("value", {})
            cid = str(val.get("id", ""))
            txt = str(val.get("text", ""))
            media_obj = val.get("media") or {}
            mid = str(media_obj.get("id", "")) or None
            from_obj = val.get("from") or {}
            uname = str(from_obj.get("username", ""))
            res = await dm_svc.process_comment_event(
                comment_id=cid,
                text=txt,
                media_id=mid,
                username=uname,
            )
            handled.append(res)

    return {"status": "OK", "handled": handled}


@router.post("/comments/poll")
async def poll_pdf_comments(
    dry_run: bool = Query(False),
    user: Dict[str, Any] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    dm_svc = DSACommentDMService()
    return await dm_svc.poll_and_reply_pdf_comments(dry_run=dry_run)


@router.get("/dm-logs")
async def get_dm_logs(user: Dict[str, Any] = Depends(get_optional_current_user)) -> List[Dict[str, Any]]:
    return DSACommentDMService().list_recent_logs(limit=50)


@router.get("/season2/topics")
async def list_season2_topics(user: Dict[str, Any] = Depends(get_optional_current_user)) -> List[Dict[str, Any]]:
    """Season 2 (Day 31+): How Computers, Apps & Operating Systems Work (MiniMax-H3 Shot Table + Prompts)."""
    from backend.app.dsa.season2_topics import get_all_season2_topics

    return [
        {
            "topic_index": t.topic_index,
            "slot_day": t.slot_day,
            "slot_number": t.slot_number,
            "category": t.category,
            "title": t.title,
            "flow_nodes": t.flow_nodes,
            "h3_clips_count": len(t.h3_prompts),
        }
        for t in get_all_season2_topics()
    ]


_cron_inflight_slots: set = set()


@router.api_route("/cron/tick", methods=["GET", "POST"])
async def cloud_cron_tick() -> Dict[str, Any]:
    """Cloud-safe GET/POST endpoint for cron-job.org / UptimeRobot / Render pings (< 1s response).

    Keeps Render free tier awake, queues 'PDF' comment DM polling, and dispatches due 07:00/18:00 IST
    DSA slot generation asynchronously without exceeding 30s external cron timeouts.
    """
    import zoneinfo
    from backend.app.core.cron_scheduler import get_slots_published_today, is_within_slot_window

    tz = zoneinfo.ZoneInfo(settings.timezone)
    now = datetime.now(tz)
    today_str = now.strftime("%Y-%m-%d")
    pub_today = await get_slots_published_today(now, tz)

    # Background comment DM poll only when enabled (avoids Meta #10 errors when DM scope is absent)
    if getattr(settings, "enable_comment_dm_polling", False):
        asyncio.create_task(DSACommentDMService().poll_and_reply_pdf_comments(dry_run=False))

    due_slot = None
    if is_within_slot_window(now, settings.slot1_time, window_minutes=45) and pub_today == 0:
        due_slot = 1
    elif is_within_slot_window(now, settings.slot2_time, window_minutes=45) and pub_today < settings.daily_reel_limit:
        due_slot = 2

    slot_queued = False
    if due_slot is not None and getattr(settings, "enable_render_in_cloud_cron", False):
        sig = f"{today_str}_slot{due_slot}"
        if sig not in _cron_inflight_slots:
            _cron_inflight_slots.add(sig)
            slot_queued = True

            async def _bg_slot(s_idx: int, s_sig: str) -> None:
                try:
                    await DSADailyScheduler().execute_daily_slot(slot_index=s_idx, auto_publish=True, dry_run=False)
                finally:
                    _cron_inflight_slots.discard(s_sig)

            asyncio.create_task(_bg_slot(due_slot, sig))

    return {
        "status": "TICK_OK",
        "ist_time": now.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "published_today": pub_today,
        "due_slot": due_slot,
        "slot_queued": slot_queued,
    }
