"""Persistent state store for the Top-Company DSA Daily Automation Platform (MongoDB + local JSON)."""

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.app.core.db import AsyncMongoDB
from backend.app.core.logging import logger
from backend.app.dsa.curriculum import get_all_dsa_problems
from backend.app.dsa.models import DSAOperationalState
from backend.app.dsa.video_engine import get_dsa_dir


class DSAStore:
    """Thread/async-safe store for DSA problem packages and operational publishing state."""

    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.root = get_dsa_dir(base_dir)
        self.state_file = self.root / "logs" / "dsa_state.json"

    def _read_local(self) -> Dict[str, Any]:
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text(encoding="utf-8"))
            except Exception as e:
                logger.warning(f"[DSAStore] Failed reading local state: {e}")
        return {"problems": {}}

    def _write_local(self, data: Dict[str, Any]) -> None:
        payload = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        tmp = self.state_file.with_suffix(".tmp")
        for attempt in range(6):
            try:
                tmp.write_text(payload, encoding="utf-8")
                tmp.replace(self.state_file)
                return
            except PermissionError:
                time.sleep(0.08 * (attempt + 1))
        self.state_file.write_text(payload, encoding="utf-8")

    def _default_states(self) -> Dict[int, DSAOperationalState]:
        out: Dict[int, DSAOperationalState] = {}
        for p in get_all_dsa_problems():
            vid = self.root / "generated_videos" / f"dsa_{p.problem_index:02d}_lc{p.leetcode_number}.mp4"
            sub = self.root / "subtitles" / f"dsa_{p.problem_index:02d}_lc{p.leetcode_number}.ass"
            kf = self.root / "keyframes" / f"dsa_{p.leetcode_number:03d}_anchor_frame.png"
            h3 = self.root / "video_prompts" / f"dsa_{p.problem_index:02d}_h3_prompts.json"
            out[p.problem_index] = DSAOperationalState(
                problem_index=p.problem_index,
                leetcode_number=p.leetcode_number,
                title=p.title,
                slot_day=p.slot_day,
                slot_number=p.slot_number,
                companies=p.companies,
                video_status="GENERATED" if vid.exists() and vid.stat().st_size > 10000 else "PENDING",
                video_path=str(vid) if vid.exists() else None,
                subtitle_path=str(sub) if sub.exists() else None,
                preview_keyframe_path=str(kf) if kf.exists() else None,
                h3_prompts_path=str(h3) if h3.exists() else None,
            )
        return out

    async def list_states(self) -> List[DSAOperationalState]:
        defaults = self._default_states()
        saved_map: Dict[str, Any] = self._read_local().get("problems", {})
        db = AsyncMongoDB.get_db()
        if db is not None:
            try:
                async for doc in db.dsa_problems.find():
                    idx = doc.get("problem_index")
                    if idx is not None:
                        saved_map[str(idx)] = {k: v for k, v in doc.items() if k != "_id"}
            except Exception as e:
                logger.warning(f"[DSAStore] Mongo read note: {e}")

        merged: List[DSAOperationalState] = []
        for idx in sorted(defaults.keys()):
            base = defaults[idx].model_dump()
            if str(idx) in saved_map:
                for k, v in saved_map[str(idx)].items():
                    if v is not None or k == "last_error":
                        base[k] = v
            # Re-verify file presence on disk cleanly
            if base.get("video_path") and not Path(base["video_path"]).exists():
                base["video_status"] = "PENDING"
                base["video_path"] = None
            merged.append(DSAOperationalState(**base))
        return merged

    async def get_state(self, problem_index: int) -> DSAOperationalState:
        for st in await self.list_states():
            if st.problem_index == problem_index:
                return st
        raise KeyError(f"DSA problem #{problem_index} not found.")

    async def upsert_state(self, problem_index: int, updates: Dict[str, Any]) -> DSAOperationalState:
        cur = await self.get_state(problem_index)
        data = cur.model_dump()
        data.update(updates)
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        validated = DSAOperationalState(**data)

        local = self._read_local()
        local.setdefault("problems", {})[str(problem_index)] = validated.model_dump()
        self._write_local(local)

        db = AsyncMongoDB.get_db()
        if db is not None:
            try:
                await db.dsa_problems.update_one(
                    {"problem_index": problem_index},
                    {"$set": validated.model_dump()},
                    upsert=True,
                )
            except Exception as e:
                logger.warning(f"[DSAStore] Mongo write note: {e}")
        return validated
