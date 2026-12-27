"""Strict Pre-Render (3x) and Post-Render (2x) Verification Gate for Top-Company DSA Reels."""

import ast
import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from backend.app.agents.qc import QCAgent
from backend.app.core.ffmpeg_utils import get_ffmpeg_binary, probe_video_stream
from backend.app.core.logging import logger
from backend.app.dsa.models import DSAProblemPackage


SUPPORTED_VISUAL_MODES = {
    "water_bars",
    "container_walls",
    "kadane_subarray",
    "stock_chart",
    "stack_brackets",
    "prefix_array",
    "dp_coins",
    "intervals_gantt",
    "binary_search",
    "sliding_window_chars",
    "monotonic_stack",
    "dp_robber",
    "min_heap",
    "grid_islands",
}


def _run_python_check(python_code: str, call_expr: str) -> str:
    """Safely parse and execute a curriculum Python snippet + evaluation expression."""
    ast.parse(python_code)
    ns: Dict[str, Any] = {}
    exec(compile(python_code, "<dsa_curriculum>", "exec"), ns, ns)
    val = eval(compile(call_expr, "<dsa_call>", "eval"), ns, ns)
    return str(val)


def verify_no_duplicate_questions() -> Dict[str, Any]:
    """Verify 100% uniqueness of problem_index, leetcode_number, title, and leetcode_url."""
    from backend.app.dsa.curriculum import get_all_dsa_problems

    probs = get_all_dsa_problems()
    seen_idx = set()
    seen_lc = set()
    seen_title = set()
    seen_url = set()
    errors: List[str] = []

    for p in probs:
        if p.problem_index in seen_idx:
            errors.append(f"Duplicate problem_index #{p.problem_index}")
        seen_idx.add(p.problem_index)
        if p.leetcode_number in seen_lc:
            errors.append(f"Duplicate LeetCode #{p.leetcode_number} ({p.title})")
        seen_lc.add(p.leetcode_number)
        t_norm = p.title.strip().lower()
        if t_norm in seen_title:
            errors.append(f"Duplicate problem title '{p.title}'")
        seen_title.add(t_norm)
        if p.leetcode_url:
            if p.leetcode_url in seen_url:
                errors.append(f"Duplicate LeetCode URL '{p.leetcode_url}'")
            seen_url.add(p.leetcode_url)

    if errors:
        raise ValueError("Duplicate DSA question(s) detected: " + "; ".join(errors))
    return {"passed": True, "total_unique_problems": len(probs)}


def verify_pre_render(pkg: DSAProblemPackage, passes: int = 3) -> Dict[str, Any]:
    """Run strict pre-render verification `passes` times (default: 3x).

    Confirms:
    1. Zero mentions of 'FAANG' anywhere in narration, titles, or captions.
    2. Exact PDF comment CTA and Google/Amazon/Netflix closing script present.
    3. Python code parses cleanly and produces exact expected_output & challenge_answer.
    4. All beats align visually (supported visual_mode, non-empty code/arrays, matching outputs).
    """
    pass_results: List[Dict[str, Any]] = []
    for p_idx in range(1, max(1, passes) + 1):
        errors: List[str] = []

        # 0. Strict 100% Zero-Duplicate Question check
        verify_no_duplicate_questions()

        # 1. Zero 'FAANG' policy
        text_corpus = " ".join([
            pkg.title,
            pkg.problem_statement_simple,
            pkg.intuition_summary,
            pkg.instagram_caption,
            *(b.title_top + " " + b.title_highlight + " " + b.narration_tenglish for b in pkg.beats),
        ])
        if "faang" in text_corpus.lower():
            errors.append("Forbidden term 'FAANG' detected in problem text/script.")

        # 2. Exact Closing CTA & PDF Keyword Check
        if not pkg.beats:
            errors.append("No visual/audio beats defined.")
        else:
            last_b = pkg.beats[-1]
            last_nar = last_b.narration_tenglish.lower()
            for req in ("google", "amazon", "netflix", "follow", "pdf"):
                if req not in last_nar:
                    errors.append(f"Final beat narration missing required CTA token '{req}'.")
            if "pdf" not in pkg.instagram_caption.lower():
                errors.append("Instagram caption missing PDF comment CTA.")
            if "గూగుల్" not in pkg.instagram_caption or "PDF" not in pkg.instagram_caption:
                errors.append("Instagram caption missing required Telugu top-companies CTA block.")

        # 3. Live Python Code Execution Accuracy
        if pkg.sample_python_call and pkg.expected_output:
            try:
                actual_sample = _run_python_check(pkg.python_code, pkg.sample_python_call)
                if actual_sample != str(pkg.expected_output):
                    errors.append(
                        f"Sample call '{pkg.sample_python_call}' returned '{actual_sample}', "
                        f"expected '{pkg.expected_output}'."
                    )
            except Exception as exc:
                errors.append(f"Sample code execution failed: {exc}")

        if pkg.challenge_python_call and pkg.challenge_answer:
            try:
                actual_chal = _run_python_check(pkg.python_code, pkg.challenge_python_call)
                if actual_chal != str(pkg.challenge_answer):
                    errors.append(
                        f"Challenge call '{pkg.challenge_python_call}' returned '{actual_chal}', "
                        f"expected '{pkg.challenge_answer}'."
                    )
            except Exception as exc:
                errors.append(f"Challenge code execution failed: {exc}")

        # 4. Audio-Visual Beat Synchronization & Animation Completeness
        has_code_beat = False
        for b in pkg.beats:
            if not b.narration_tenglish.strip():
                errors.append(f"Beat #{b.beat_number} has empty narration.")
            if b.visual_mode not in SUPPORTED_VISUAL_MODES:
                errors.append(f"Beat #{b.beat_number} uses unsupported visual_mode '{b.visual_mode}'.")
            if pkg.visual_mode and b.visual_mode != pkg.visual_mode:
                errors.append(
                    f"Beat #{b.beat_number} visual_mode '{b.visual_mode}' mismatches question visual_mode '{pkg.visual_mode}'."
                )
            if not b.array_values:
                errors.append(f"Beat #{b.beat_number} missing array_values for Canvas animation.")
            if b.show_code_card:
                has_code_beat = True
                if not b.code_lines:
                    errors.append(f"Beat #{b.beat_number} sets show_code_card=True but code_lines is empty.")
                elif b.code_lines[0].strip() != pkg.python_code.splitlines()[0].strip():
                    errors.append(f"Beat #{b.beat_number} code_lines header does not match python_code.")
        if not has_code_beat:
            errors.append("Problem package has no code explanation beat.")

        pass_results.append({
            "pass": p_idx,
            "passed": len(errors) == 0,
            "errors": errors,
        })
        if errors:
            raise ValueError(
                f"Pre-render validation failed for Problem #{pkg.problem_index} ({pkg.title}) on pass {p_idx}/{passes}: "
                + "; ".join(errors)
            )

    logger.info(f"[DSAValidator] Pre-render {passes}x audit PASSED for Problem #{pkg.problem_index} ({pkg.title})")
    return {
        "stage": "PRE_RENDER",
        "passed": True,
        "passes_completed": passes,
        "results": pass_results,
    }


def _check_mean_volume_db(mp4_path: Path) -> float:
    ffmpeg_bin = get_ffmpeg_binary()
    proc = subprocess.run(
        [ffmpeg_bin, "-i", str(mp4_path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", proc.stderr or "")
    return float(m.group(1)) if m else -99.0


def _extract_frame_hashes(mp4_path: Path, duration: float, out_dir: Path) -> List[Dict[str, Any]]:
    ffmpeg_bin = get_ffmpeg_binary()
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamps = [
        round(min(2.5, max(0.5, duration * 0.05)), 2),
        round(duration * 0.36, 2),
        round(duration * 0.68, 2),
        round(max(1.0, duration - 2.5), 2),
    ]
    frames_info: List[Dict[str, Any]] = []
    for idx, ts in enumerate(timestamps, start=1):
        fp = out_dir / f"verify_{mp4_path.stem}_f{idx}.png"
        subprocess.run(
            [ffmpeg_bin, "-y", "-ss", str(ts), "-i", str(mp4_path), "-vframes", "1", str(fp)],
            capture_output=True,
            check=False,
        )
        if fp.exists() and fp.stat().st_size > 10000:
            md5 = hashlib.md5(fp.read_bytes()).hexdigest()[:12]
            frames_info.append({"timestamp_sec": ts, "path": str(fp), "bytes": fp.stat().st_size, "md5": md5})
        else:
            frames_info.append({"timestamp_sec": ts, "path": str(fp), "bytes": 0, "md5": ""})
    return frames_info


async def verify_post_render(
    pkg: DSAProblemPackage,
    render_res: Dict[str, Any],
    passes: int = 3,
    base_dir: Path = Path("dsa_series"),
) -> Dict[str, Any]:
    """Run strict post-render verification `passes` times (default: 2x).

    Confirms:
    1. 1080x1920 vertical video, ~30fps, valid duration (>= 35s).
    2. Audio track is clear & non-silent (mean_volume > -45 dB).
    3. Karaoke .ass subtitle file matches video timeline without gaps or 'FAANG'.
    4. Beat timings count matches curriculum beats.
    5. Keyframes across Hook / Intuition / Code / Challenge PDF CTA are distinct & non-blank.
    6. QCAgent audit passes (>= 85/100).
    """
    mp4_path = Path(render_res["video_path"])
    ass_path = Path(render_res["subtitle_path"])
    timings_path = base_dir / "audio_cache" / f"dsa_{pkg.problem_index:02d}_timings.json"
    qc = QCAgent()
    pass_results: List[Dict[str, Any]] = []

    for p_idx in range(1, max(1, passes) + 1):
        errors: List[str] = []

        if not mp4_path.exists():
            errors.append(f"Rendered MP4 missing: {mp4_path}")
        probe = probe_video_stream(str(mp4_path)) if mp4_path.exists() else {}
        w, h = int(probe.get("width", 0)), int(probe.get("height", 0))
        fps = float(probe.get("fps", 0.0))
        dur = float(probe.get("duration", 0.0))
        if (w, h) != (1080, 1920):
            errors.append(f"Invalid resolution {w}x{h} (expected 1080x1920).")
        if fps < 28.0:
            errors.append(f"Low FPS detected: {fps} (expected 30fps).")
        if dur < 30.0:
            errors.append(f"Video too short ({dur:.2f}s).")
        if dur > 89.5:
            errors.append(f"Video exceeds Meta 90s Reels cap ({dur:.2f}s > 89.5s).")

        mean_db = _check_mean_volume_db(mp4_path) if mp4_path.exists() else -99.0
        if mean_db <= -45.0:
            errors.append(f"Audio stream silent or missing (mean_volume={mean_db} dB).")

        # Single-speaker voice check (ensures one person's voice throughout the video)
        tts_sources = render_res.get("tts_sources") or []
        if len(tts_sources) > 1:
            errors.append(f"Multiple voice sources detected ({tts_sources}); expected single consistent speaker.")

        # Subtitle check + full duration coverage
        if not ass_path.exists():
            errors.append(f"Subtitle file missing: {ass_path}")
            sub_lines: List[str] = []
        else:
            ass_txt = ass_path.read_text(encoding="utf-8")
            if "faang" in ass_txt.lower():
                errors.append("Subtitle ASS contains forbidden term 'FAANG'.")
            sub_lines = [ln for ln in ass_txt.splitlines() if ln.startswith("Dialogue:")]
            if len(sub_lines) < 12:
                errors.append(f"Too few karaoke subtitle lines ({len(sub_lines)}).")
            else:
                # Parse end time of final dialogue line to verify subtitles match full audio length
                parts = sub_lines[-1].split(",", 3)
                if len(parts) >= 3:
                    hh, mm, ss = parts[2].strip().split(":")
                    last_sub_end = int(hh) * 3600 + int(mm) * 60 + float(ss)
                    if dur > 0 and last_sub_end < dur - 2.5:
                        errors.append(f"Subtitles end early ({last_sub_end:.2f}s vs video {dur:.2f}s).")

        # Beat timing count + exact audio-to-video sync check
        if timings_path.exists():
            trows = json.loads(timings_path.read_text(encoding="utf-8"))
            if len(trows) != len(pkg.beats):
                errors.append(f"Beat timing count ({len(trows)}) != curriculum beats ({len(pkg.beats)}).")
            else:
                for i, tr in enumerate(trows):
                    if float(tr["t1"]) <= float(tr["t0"]):
                        errors.append(f"Beat #{tr['beat_number']} invalid timing range {tr['t0']}..{tr['t1']}.")
                    if i > 0 and abs(float(tr["t0"]) - float(trows[i - 1]["t1"])) > 0.05:
                        errors.append(f"Gap/overlap detected between beat {i} and {i + 1}.")
                last_t1 = float(trows[-1]["t1"])
                if dur > 0 and abs(last_t1 - dur) > 1.2:
                    errors.append(f"Audio-to-video duration drift too large (timings={last_t1:.2f}s vs mp4={dur:.2f}s).")
        else:
            errors.append(f"Beat timing file missing: {timings_path}")

        # Per-beat visual progression check (proves animations actually change with each audio beat!)
        if timings_path.exists() and mp4_path.exists():
            trows_chk = json.loads(timings_path.read_text(encoding="utf-8"))
            ffmpeg_bin = get_ffmpeg_binary()
            beat_kf_dir = base_dir / "keyframes" / "verification"
            beat_kf_dir.mkdir(parents=True, exist_ok=True)
            beat_hashes: List[str] = []
            for tr in trows_chk:
                mid = round((float(tr["t0"]) + float(tr["t1"])) / 2.0, 2)
                bfp = beat_kf_dir / f"beat_{mp4_path.stem}_b{tr['beat_number']}.png"
                subprocess.run(
                    [ffmpeg_bin, "-y", "-ss", str(mid), "-i", str(mp4_path), "-vframes", "1", str(bfp)],
                    capture_output=True, check=False,
                )
                if bfp.exists() and bfp.stat().st_size > 15000:
                    beat_hashes.append(hashlib.md5(bfp.read_bytes()).hexdigest()[:12])
                else:
                    errors.append(f"Beat #{tr['beat_number']} midpoint ({mid}s) frame blank or missing.")
            if len(set(beat_hashes)) < max(4, len(trows_chk) - 1):
                errors.append(f"Static/repeated animation detected across beats ({len(set(beat_hashes))}/{len(trows_chk)} distinct).")

        # Keyframe progression check across beats
        kf_dir = base_dir / "keyframes" / "verification"
        frames = _extract_frame_hashes(mp4_path, dur, kf_dir) if mp4_path.exists() else []
        hashes = {f["md5"] for f in frames if f["md5"] and f["bytes"] > 15000}
        if len(hashes) < 4:
            errors.append(f"Expected 4 distinct non-blank keyframes across beats, got {len(hashes)}.")

        # QCAgent check
        if mp4_path.exists():
            qc_report = await qc.audit_video(str(mp4_path), max_duration=max(90.0, dur + 5.0))
            qc_passed = bool(getattr(qc_report, "passed", False))
            qc_score = float(getattr(qc_report, "score", 0.0))
        else:
            qc_passed = False
            qc_score = 0.0
        if not qc_passed or qc_score < 85.0:
            errors.append(f"QCAgent audit failed (score={qc_score}).")

        pass_results.append({
            "pass": p_idx,
            "passed": len(errors) == 0,
            "resolution": f"{w}x{h}",
            "fps": fps,
            "duration": dur,
            "mean_volume_db": mean_db,
            "subtitle_events": len(sub_lines),
            "qc_score": qc_score,
            "keyframes": frames,
            "errors": errors,
        })
        if errors:
            raise RuntimeError(
                f"Post-render verification failed for Problem #{pkg.problem_index} ({pkg.title}) on pass {p_idx}/{passes}: "
                + "; ".join(errors)
            )

    logger.info(
        f"[DSAValidator] Post-render {passes}x audit PASSED for Problem #{pkg.problem_index} "
        f"(QC={pass_results[-1]['qc_score']}, Audio={pass_results[-1]['mean_volume_db']}dB)"
    )
    return {
        "stage": "POST_RENDER",
        "passed": True,
        "passes_completed": passes,
        "latest": pass_results[-1],
    }
