"""Automated Instagram Comment-to-DM PDF Delivery (Webhook + Periodic Graph API Poller)."""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from backend.app.config import settings
from backend.app.core.db import AsyncMongoDB
from backend.app.core.logging import logger
from backend.app.dsa.curriculum import get_dsa_problem
from backend.app.dsa.storage import DSAStore
from backend.app.dsa.video_engine import get_dsa_dir


_PDF_KEYWORD_RE = re.compile(r"\bpdf\b", re.IGNORECASE)


class DSACommentDMService:
    """Detects 'PDF' comments on Instagram DSA Reels and sends automatic DMs with PDF & LeetCode links."""

    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.root = get_dsa_dir(base_dir)
        self.log_path = self.root / "logs" / "dm_sent_comments.json"
        self.store = DSAStore(base_dir=self.root)

    def _read_logs(self) -> Dict[str, Any]:
        if self.log_path.exists():
            try:
                return json.loads(self.log_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"processed": {}}

    def _write_logs(self, data: Dict[str, Any]) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    async def _is_processed(self, comment_id: str) -> bool:
        data = self._read_logs()
        if comment_id in data.get("processed", {}):
            if data["processed"][comment_id].get("status") in ("SENT", "REPLIED_IN_COMMENTS"):
                return True
        db = AsyncMongoDB.get_db()
        if db is not None:
            doc = await db.dsa_dm_logs.find_one({
                "comment_id": comment_id,
                "status": {"$in": ["SENT", "REPLIED_IN_COMMENTS"]},
            })
            if doc:
                return True
        return False

    async def _record_log(self, entry: Dict[str, Any]) -> None:
        data = self._read_logs()
        data.setdefault("processed", {})[entry["comment_id"]] = entry
        self._write_logs(data)
        db = AsyncMongoDB.get_db()
        if db is not None:
            await db.dsa_dm_logs.update_one(
                {"comment_id": entry["comment_id"]},
                {"$set": entry},
                upsert=True,
            )

    def build_dm_message(self, problem_index: Optional[int] = None) -> str:
        base_url = settings.clean_public_media_base_url
        master_pdf_url = f"{base_url}/api/dsa/pdf/latest"
        parts = [
            "Hey! Here is your Top-Company Python DSA PDF (Questions + Optimal Python Code + Outputs + Clickable LeetCode Links):",
            "",
            f"All Questions Handbook PDF: {master_pdf_url}",
        ]
        if problem_index is not None:
            try:
                pkg = get_dsa_problem(problem_index)
                parts.extend([
                    "",
                    f"Today's Problem #{pkg.problem_index:02d} ({pkg.title}) PDF: {base_url}/api/dsa/pdf/{pkg.problem_index}",
                    f"Practice on LeetCode: {pkg.leetcode_url}",
                ])
            except KeyError:
                pass
        parts.extend([
            "",
            "Daily 2 new Google, Amazon, Netflix DSA questions kosam @the_python_master ni follow avvadam marchipokandi!",
        ])
        return "\n".join(parts)

    async def send_comment_reply_fallback(
        self,
        comment_id: str,
        problem_index: Optional[int] = None,
        commenter_username: str = "",
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        """Official Meta fallback using instagram_manage_comments when instagram_manage_messages isn't enabled."""
        base_url = settings.clean_public_media_base_url
        pdf_url = f"{base_url}/api/dsa/pdf/{problem_index}" if problem_index else f"{base_url}/api/dsa/pdf/latest"
        master_url = f"{base_url}/api/dsa/pdf/latest"
        prefix = f"@{commenter_username} " if commenter_username else ""
        reply_text = (
            f"{prefix}Here is your Top-Company Python DSA PDF (Questions + Optimal Code + LeetCode Links):\n"
            f"All Questions Handbook: {master_url}\n"
            f"This Problem PDF: {pdf_url}"
        )

        token = settings.effective_instagram_token
        api_ver = settings.instagram_api_version
        if dry_run or token.startswith("mock_"):
            return {"status": "DRY_RUN_COMMENT_REPLIED", "comment_id": comment_id, "reply_text": reply_text}

        url = f"https://graph.facebook.com/{api_ver}/{comment_id}/replies"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, params={"message": reply_text, "access_token": token})
            data = resp.json()

        if resp.status_code == 200 and "id" in data:
            logger.info(f"[DSACommentDM] Replied publicly to comment {comment_id} with PDF link (reply_id={data['id']})")
            return {
                "status": "REPLIED_IN_COMMENTS",
                "comment_id": comment_id,
                "reply_id": data["id"],
                "username": commenter_username,
                "problem_index": problem_index,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        err = data.get("error", {})
        return {
            "status": "FAILED",
            "comment_id": comment_id,
            "meta_error_code": err.get("code"),
            "error": err.get("message", resp.text[:250]),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    async def send_private_reply_dm(
        self,
        comment_id: str,
        problem_index: Optional[int] = None,
        commenter_username: str = "",
        dry_run: bool = False,
        fallback_to_comment_reply: bool = False,
    ) -> Dict[str, Any]:
        """Send direct PDF file attachment into the commenter's Instagram DM, then reply on comment.

        Uses Meta's official `attachment: {type: "file"}` payload (PDF <= 25 MB, no text link),
        then posts `Sent to your DMs!` on the comment ONLY after DM API confirms 200 OK.
        """
        if await self._is_processed(comment_id):
            return {"status": "SKIPPED_DUPLICATE", "comment_id": comment_id}

        base_url = settings.clean_public_media_base_url
        pdf_url = f"{base_url}/api/dsa/pdf/latest"
        token = settings.effective_instagram_token
        ig_id = settings.effective_instagram_account_id
        api_ver = settings.instagram_api_version

        dm_payload = {
            "recipient": {"comment_id": comment_id},
            "message": {
                "attachment": {
                    "type": "file",
                    "payload": {
                        "url": pdf_url,
                        "is_reusable": True,
                    },
                }
            },
        }

        if dry_run or token.startswith("mock_"):
            entry = {
                "comment_id": comment_id,
                "username": commenter_username,
                "problem_index": problem_index,
                "status": "DRY_RUN_SENT" if dry_run else "MOCK_SENT",
                "pdf_attachment_url": pdf_url,
                "comment_reply": f"@{commenter_username} Sent to your DMs! Check your inbox." if commenter_username else "Sent to your DMs! Check your inbox.",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            await self._record_log(entry)
            return entry

        url = f"https://graph.facebook.com/{api_ver}/{ig_id}/messages"
        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(
                url,
                params={"access_token": token},
                json=dm_payload,
            )
            data = resp.json()

        if resp.status_code == 200 and "error" not in data:
            # DM with direct PDF attachment succeeded! Now reply publicly on comment: "Sent to your DMs"
            prefix = f"@{commenter_username} " if commenter_username else ""
            confirm_msg = f"{prefix}Sent to your DMs! Check your inbox."
            reply_id = None
            try:
                async with httpx.AsyncClient(timeout=20.0) as client:
                    r_rep = await client.post(
                        f"https://graph.facebook.com/{api_ver}/{comment_id}/replies",
                        params={"message": confirm_msg, "access_token": token},
                    )
                    if r_rep.status_code == 200:
                        reply_id = r_rep.json().get("id")
            except Exception as rep_err:
                logger.warning(f"[DSACommentDM] PDF DM sent, but confirm comment reply note: {rep_err}")

            entry = {
                "comment_id": comment_id,
                "username": commenter_username,
                "problem_index": problem_index,
                "status": "SENT",
                "message_id": data.get("message_id") or data.get("id"),
                "recipient_id": data.get("recipient_id"),
                "reply_id": reply_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            await self._record_log(entry)
            logger.info(f"[DSACommentDM] Sent direct PDF file DM + confirmed reply for @{commenter_username}")
            return entry

        err = data.get("error", {})
        code = err.get("code")
        msg = err.get("message", resp.text[:250])
        is_perm_err = code in (3, 10, 190, 200) or "permission" in msg.lower()
        if is_perm_err and fallback_to_comment_reply:
            logger.info(f"[DSACommentDM] DM permission absent on comment {comment_id}; using comment-reply fallback...")
            reply_res = await self.send_comment_reply_fallback(
                comment_id=comment_id,
                problem_index=problem_index,
                commenter_username=commenter_username,
                dry_run=dry_run,
            )
            await self._record_log(reply_res)
            return reply_res

        status_tag = "PENDING_DM_PERMISSION" if is_perm_err else "FAILED"
        entry = {
            "comment_id": comment_id,
            "username": commenter_username,
            "problem_index": problem_index,
            "status": status_tag,
            "meta_error_code": code,
            "error": msg,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        await self._record_log(entry)
        logger.warning(f"[DSACommentDM] Direct PDF DM blocked ({status_tag}) on comment {comment_id}: {msg}")
        return entry

    async def process_comment_event(
        self,
        comment_id: str,
        text: str,
        media_id: Optional[str] = None,
        username: str = "",
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        """Inspect a single comment event; if it asks for 'PDF', send matching DM."""
        if not comment_id or not _PDF_KEYWORD_RE.search(text or ""):
            return {"status": "IGNORED_NO_KEYWORD", "comment_id": comment_id}

        matched_problem: Optional[int] = None
        if media_id:
            states = await self.store.list_states()
            for st in states:
                if st.instagram_media_id == str(media_id):
                    matched_problem = st.problem_index
                    break

        return await self.send_private_reply_dm(
            comment_id=str(comment_id),
            problem_index=matched_problem,
            commenter_username=username,
            dry_run=dry_run,
        )

    async def poll_and_reply_pdf_comments(self, dry_run: bool = False) -> Dict[str, Any]:
        """Poll comments on all published DSA Reels and reply to new 'PDF' requests automatically."""
        token = settings.effective_instagram_token
        if token.startswith("mock_"):
            return {"status": "SKIPPED_MOCK_TOKEN", "checked_media": 0, "results": []}

        states = await self.store.list_states()
        media_map: Dict[str, int] = {
            str(s.instagram_media_id): s.problem_index
            for s in states
            if s.publish_status == "PUBLISHED" and s.instagram_media_id
        }
        api_ver = settings.instagram_api_version
        results: List[Dict[str, Any]] = []

        async with httpx.AsyncClient(timeout=30.0) as client:
            for media_id, prob_idx in media_map.items():
                try:
                    resp = await client.get(
                        f"https://graph.facebook.com/{api_ver}/{media_id}/comments",
                        params={"fields": "id,text,username,timestamp", "limit": "50", "access_token": token},
                    )
                    payload = resp.json()
                    for c in payload.get("data", []):
                        cid = str(c.get("id", ""))
                        txt = str(c.get("text", ""))
                        uname = str(c.get("username", ""))
                        if cid and _PDF_KEYWORD_RE.search(txt):
                            res = await self.send_private_reply_dm(
                                comment_id=cid,
                                problem_index=prob_idx,
                                commenter_username=uname,
                                dry_run=dry_run,
                            )
                            if res.get("status") != "SKIPPED_DUPLICATE":
                                results.append(res)
                except Exception as exc:
                    logger.warning(f"[DSACommentDM] Failed polling comments for media {media_id}: {exc}")

        return {
            "status": "POLLED",
            "checked_media": len(media_map),
            "handled_count": len(results),
            "results": results,
        }

    def list_recent_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        data = self._read_logs().get("processed", {})
        items = list(data.values())
        items.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return items[:limit]
