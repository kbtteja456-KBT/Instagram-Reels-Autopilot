"""Top-Company DSA 1080x1920 2.5D Isometric Visual Video Engine + MiniMax-H3 Production Exporter.

Matches the viral visual craft of modern Tinglish coding explainers:
- Deep midnight-sapphire radial spotlight stage + drifting particles + faint code symbols
- Glowing elliptical spotlight floor ring
- True 2.5D frosted-glass isometric bars + glowing aqua water volumes + gold/pink coin tokens
- Smooth parabolic orb arcs + red-cross wrong-answer countdown beats
- Drop-in macOS dark Python code editor with line-by-line spotlight above the 3D stage
- Real Gemini TTS (Charon) / Edge-TTS narration + synced SFX (tick/buzzer/pop/keyboard/ding) + ducked BGM
- Word-by-word karaoke ASS subtitles (faster-whisper timestamp alignment onto exact Tinglish text)
- Full MiniMax-H3 shot table + T2VA/Ref2VA prompts + anchor keyframe image saved under dsa_series/
"""

import asyncio
import gc
import json
import math
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import edge_tts
from PIL import Image, ImageDraw, ImageFont

from backend.app.config import settings
from backend.app.core.ffmpeg_utils import get_ffmpeg_binary, probe_audio_duration, probe_video_stream
from backend.app.core.logging import logger
from backend.app.dsa.alerts import VoicePoolExhaustedError
from backend.app.dsa.curriculum import get_dsa_problem
from backend.app.dsa.models import DSABeatSpec, DSAProblemPackage
from backend.app.dsa.validator import verify_post_render, verify_pre_render
from backend.app.providers.tts.gemini_tts_provider import GeminiTTSProvider

WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Midnight-Sapphire Palette (distinct from old dark-green series; matches sleek tech explainer style)
BG_OUTER = (5, 13, 36)
BG_INNER = (14, 52, 122)
WHITE = (248, 250, 252)
SOFT_SILVER = (203, 213, 225)
GOLD = (250, 204, 21)
AMBER = (245, 158, 11)
CYAN = (56, 189, 248)
AQUA_BRIGHT = (34, 211, 238)
EMERALD = (52, 211, 153)
CRIMSON = (239, 68, 68)
PINK_Q = (244, 114, 182)
EDITOR_BG = (13, 18, 30)
GLASS_FRONT = (24, 72, 162, 165)
GLASS_SIDE = (14, 46, 112, 185)
GLASS_TOP = (76, 148, 240, 175)
GLASS_EDGE = (147, 197, 253, 220)
WATER_FRONT = (6, 182, 212, 170)
WATER_TOP = (103, 232, 249, 200)
WATER_SIDE = (8, 145, 178, 190)


def _load_font(names: List[str], size: int) -> ImageFont.ImageFont:
    for d in (Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype"), Path("/usr/share/fonts")):
        for n in names:
            p = d / n
            if p.exists():
                try:
                    return ImageFont.truetype(str(p), size)
                except Exception:
                    pass
    return ImageFont.load_default()


FONT_HERO = _load_font(["arialbd.ttf", "DejaVuSans-Bold.ttf"], 54)
FONT_TITLE = _load_font(["arialbd.ttf", "DejaVuSans-Bold.ttf"], 42)
FONT_H2 = _load_font(["arialbd.ttf", "DejaVuSans-Bold.ttf"], 32)
FONT_PILL = _load_font(["arialbd.ttf", "DejaVuSans-Bold.ttf"], 22)
FONT_COIN = _load_font(["arialbd.ttf", "DejaVuSans-Bold.ttf"], 21)
FONT_CODE = _load_font(["consolab.ttf", "DejaVuSansMono-Bold.ttf", "consola.ttf"], 24)
FONT_TINY = _load_font(["arial.ttf", "DejaVuSans.ttf"], 20)


def get_dsa_dir(base_dir: Optional[Path] = None) -> Path:
    root = base_dir or (Path(__file__).resolve().parent.parent.parent.parent / "dsa_series")
    for sub in ("packages", "video_prompts", "keyframes", "generated_videos", "subtitles", "logs"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    return root


def _tokenize_py(line: str) -> List[Tuple[str, Tuple[int, int, int]]]:
    kws = {
        "def", "return", "import", "from", "if", "else", "elif", "for", "while", "in",
        "and", "or", "not", "True", "False", "None",
    }
    builtins = {"len", "max", "min", "range", "enumerate", "print", "heapq"}
    pat = re.compile(r'(\".*?\"|\'.*?\'|\#.*|\b\d+(?:\.\d+)?\b|\b[a-zA-Z_]\w*\b|[^\s\w]|\s+)')
    out = []
    for m in pat.finditer(line):
        tok = m.group()
        if tok.startswith("#"):
            out.append((tok, (120, 138, 165)))
        elif (tok.startswith('"') and tok.endswith('"')) or (tok.startswith("'") and tok.endswith("'")):
            out.append((tok, EMERALD))
        elif re.match(r"^\d+(\.\d+)?$", tok):
            out.append((tok, GOLD))
        elif tok in kws:
            out.append((tok, PINK_Q))
        elif tok in builtins:
            out.append((tok, CYAN))
        else:
            out.append((tok, WHITE))
    return out


def _create_sapphire_backdrop() -> Image.Image:
    """Create cached 1080x1920 midnight-sapphire radial spotlight canvas with ambient glyphs."""
    # Render radial glow at 1/4 res and smoothly upscale for crisp gradient without banding
    sw, sh = WIDTH // 4, HEIGHT // 4
    small = Image.new("RGB", (sw, sh), BG_OUTER)
    px = small.load()
    cx, cy = sw * 0.5, sh * 0.48
    max_d = math.hypot(sw * 0.65, sh * 0.55)
    for y in range(sh):
        dy = y - cy
        for x in range(sw):
            d = math.hypot(x - cx, dy)
            t = max(0.0, 1.0 - (d / max_d)) ** 1.75
            r = int(BG_OUTER[0] + (BG_INNER[0] - BG_OUTER[0]) * t)
            g = int(BG_OUTER[1] + (BG_INNER[1] - BG_OUTER[1]) * t)
            b = int(BG_OUTER[2] + (BG_INNER[2] - BG_OUTER[2]) * t)
            px[x, y] = (r, g, b)
    base = small.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR).convert("RGBA")

    # Faint background ambient code glyphs (exact subtle depth touch from reference video)
    glyph_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glyph_layer)
    glyph_spots = [
        (75, 290, "</>", 52),
        (900, 320, "{ }", 52),
        (90, 810, "[ ]", 54),
        (920, 740, "O(N)", 36),
        (140, 1520, "def", 38),
        (880, 1460, "->", 44),
    ]
    for gx, gy, txt, sz in glyph_spots:
        gf = _load_font(["consolab.ttf", "DejaVuSansMono-Bold.ttf"], sz)
        gd.text((gx, gy), txt, fill=(147, 197, 253, 22), font=gf)

    # Static glowing stage ring near floor of 3D stage
    gd.ellipse([70, 1185, WIDTH - 70, 1345], outline=(103, 232, 249, 105), width=3)
    gd.ellipse([130, 1205, WIDTH - 130, 1325], outline=(56, 189, 248, 45), width=2)

    return Image.alpha_composite(base, glyph_layer)


def _draw_pill(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y0: int,
    text: str,
    border_col: Tuple[int, int, int],
    text_col: Tuple[int, int, int] = WHITE,
    fill_col: Tuple[int, int, int, int] = (10, 22, 52, 200),
    font: ImageFont.ImageFont = FONT_PILL,
) -> int:
    tw = draw.textlength(text, font=font)
    pw = int(tw + 44)
    ph = 44
    x0 = int(cx - pw / 2)
    draw.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=22, fill=fill_col, outline=border_col, width=2)
    draw.text((x0 + 22, y0 + 10), text, fill=text_col, font=font)
    return y0 + ph


def _draw_3d_prism(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y_bot: int,
    w: int,
    h: int,
    dx_iso: int,
    dy_iso: int,
    front_col: Tuple[int, int, int, int],
    top_col: Tuple[int, int, int, int],
    side_col: Tuple[int, int, int, int],
    edge_col: Tuple[int, int, int, int],
) -> Tuple[int, int]:
    """Draw one translucent 2.5D isometric glass column and return its top-center (tx, ty)."""
    if h <= 2:
        # Flat zero-height pad outline on the floor
        base_pts = [(x0, y_bot), (x0 + w, y_bot), (x0 + w + dx_iso, y_bot - dy_iso), (x0 + dx_iso, y_bot - dy_iso)]
        draw.polygon(base_pts, fill=(24, 72, 162, 55), outline=(147, 197, 253, 120))
        return int(x0 + w / 2 + dx_iso / 2), int(y_bot - dy_iso / 2)

    y_top = y_bot - h
    # Side right face
    side_pts = [
        (x0 + w, y_top),
        (x0 + w + dx_iso, y_top - dy_iso),
        (x0 + w + dx_iso, y_bot - dy_iso),
        (x0 + w, y_bot),
    ]
    draw.polygon(side_pts, fill=side_col, outline=edge_col)
    # Front face
    front_pts = [(x0, y_top), (x0 + w, y_top), (x0 + w, y_bot), (x0, y_bot)]
    draw.polygon(front_pts, fill=front_col, outline=edge_col)
    # Top cap diamond
    top_pts = [
        (x0, y_top),
        (x0 + dx_iso, y_top - dy_iso),
        (x0 + w + dx_iso, y_top - dy_iso),
        (x0 + w, y_top),
    ]
    draw.polygon(top_pts, fill=top_col, outline=edge_col)
    return int(x0 + w / 2 + dx_iso / 2), int(y_top - dy_iso / 2)


def _draw_dsa_frame(
    backdrop: Image.Image,
    pkg: DSAProblemPackage,
    beat: DSABeatSpec,
    progress: float,
    global_t: float,
) -> Image.Image:
    """Render one 1080x1920 2.5D DSA frame synchronized to beat progress [0, 1]."""
    canvas = backdrop.copy()
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 1. Animated drifting ambient micro-stars
    for i in range(28):
        sx = (i * 173 + 61) % WIDTH
        sy = int(((i * 257 + global_t * (18 + (i % 4) * 7))) % HEIGHT)
        r = 2 if i % 3 else 3
        alpha = 90 + (i % 5) * 28
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(226, 232, 240, alpha))

    # 2. Top Safe-Zone Brand & Company Pills
    y_cursor = _draw_pill(d, WIDTH // 2, 108, pkg.series_badge, border_col=(203, 213, 225))
    if beat.title_top:
        _draw_pill(d, WIDTH // 2, y_cursor + 14, beat.title_top, border_col=AMBER, text_col=GOLD)

    # 3. Bold Kinetic Title (unless compact during code_drop)
    title_y = 228 if not beat.show_code_card else 218
    if beat.title_highlight:
        ht = beat.title_highlight
        hw = d.textlength(ht, font=FONT_HERO if len(ht) <= 20 else FONT_TITLE)
        fnt = FONT_HERO if len(ht) <= 20 else FONT_TITLE
        tx = int((WIDTH - hw) / 2)
        d.text((tx + 3, title_y + 4), ht, fill=(2, 6, 23, 190), font=fnt)
        t_col = CRIMSON if beat.beat_type == "wrong_guess" else GOLD
        d.text((tx, title_y), ht, fill=t_col, font=fnt)

    # 4. Beat-specific Upper UI Pills (wrong_guess red-X badges, formula pills, or CTA badges)
    if beat.wrong_badges:
        total_w = len(beat.wrong_badges) * 250
        start_x = (WIDTH - total_w) // 2 + 125
        for idx, wb in enumerate(beat.wrong_badges[:2]):
            cx = start_x + idx * 250
            cy = 345
            _draw_pill(d, cx, cy, wb, border_col=WHITE, text_col=WHITE, font=FONT_TITLE)
            if progress > 0.35:
                # Bold red X slash across wrong answer pill
                d.line([(cx - 90, cy - 4), (cx + 90, cy + 50)], fill=CRIMSON, width=9)
                d.line([(cx - 90, cy + 50), (cx + 90, cy - 4)], fill=CRIMSON, width=9)

    if beat.pill_badges and not beat.show_code_card:
        py = 315
        gap = 280
        sx = WIDTH // 2 - ((len(beat.pill_badges) - 1) * gap) // 2
        for idx, pb in enumerate(beat.pill_badges[:2]):
            col = AQUA_BRIGHT if idx == 0 else AMBER
            _draw_pill(d, sx + idx * gap, py, pb, border_col=col, text_col=WHITE)

    if beat.equation_badges and not beat.show_code_card:
        eq_txt = "   •   ".join(beat.equation_badges)
        _draw_pill(d, WIDTH // 2, 322, eq_txt, border_col=AQUA_BRIGHT, text_col=WHITE, font=FONT_H2)

    # 5. Drop-in macOS Python Code Window (cleanly above 3D stage)
    if beat.show_code_card and beat.code_lines:
        wx0, wy0, wx1, wy1 = 76, 315, WIDTH - 76, 860
        d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=24, fill=(13, 18, 30, 245), outline=AMBER, width=3)
        d.rounded_rectangle([wx0, wy0, wx1, wy0 + 48], radius=24, fill=(24, 32, 50, 255))
        d.rectangle([wx0, wy0 + 28, wx1, wy0 + 48], fill=(24, 32, 50, 255))
        for dx, col in ((wx0 + 28, CRIMSON), (wx0 + 56, GOLD), (wx0 + 84, EMERALD)):
            d.ellipse([dx, wy0 + 16, dx + 14, wy0 + 30], fill=col)
        fw = d.textlength(beat.code_filename, font=FONT_TINY)
        d.text((wx1 - fw - 26, wy0 + 13), beat.code_filename, fill=SOFT_SILVER, font=FONT_TINY)

        lines = beat.code_lines[:12]
        reveal = max(1, min(len(lines), int(math.ceil(progress * len(lines) * 1.15))))
        ly = wy0 + 68
        for i, line in enumerate(lines):
            if i >= reveal:
                break
            is_hi = (i + 1) in beat.active_code_lines and i == reveal - 1
            if is_hi:
                d.rectangle([wx0 + 14, ly - 3, wx1 - 14, ly + 32], fill=(30, 58, 110, 160))
            tx = wx0 + 34
            for tok, col in _tokenize_py(line[:54]):
                d.text((tx, ly), tok, fill=col, font=FONT_CODE)
                tx += d.textlength(tok, font=FONT_CODE)
            if i == reveal - 1 and int(progress * 10) % 2 == 0:
                d.rectangle([tx + 4, ly + 2, tx + 16, ly + 28], fill=GOLD)
            ly += 39

        # Complexity footer inside code card
        if progress > 0.5:
            comp_txt = f"Time: {pkg.time_complexity}   |   Space: {pkg.space_complexity}"
            _draw_pill(d, WIDTH // 2, wy1 - 58, comp_txt, border_col=EMERALD, text_col=EMERALD, font=FONT_PILL)

    # 6. Centerpiece 2.5D Isometric Stage (pillars + trapped aqua water + orb arcs + coins)
    vals = beat.array_values or [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
    waters = beat.water_levels or [0] * len(vals)
    n_bars = len(vals)
    max_h_val = max(1, max([v + w for v, w in zip(vals, waters)] + [1]))

    stage_y_bot = 1280 if beat.show_code_card else 1255
    max_bar_px = 290 if beat.show_code_card else 520
    unit_px = max_bar_px / max_h_val

    avail_w = 820
    step_w = avail_w // n_bars
    bar_w = max(28, int(step_w * 0.78))
    dx_iso = max(10, int(bar_w * 0.34))
    dy_iso = max(8, int(bar_w * 0.24))
    x_start = (WIDTH - (n_bars * step_w)) // 2 - dx_iso // 2

    top_centers: List[Tuple[int, int]] = []
    water_tops: List[Tuple[int, int]] = []

    for idx, val in enumerate(vals):
        bx = x_start + idx * step_w
        bh = int(val * unit_px)
        is_active = idx in beat.active_indices
        f_col = (46, 118, 228, 200) if is_active else GLASS_FRONT
        t_col = (125, 211, 252, 215) if is_active else GLASS_TOP
        e_col = (125, 211, 252, 255) if is_active else GLASS_EDGE

        bar_top = _draw_3d_prism(d, bx, stage_y_bot, bar_w, bh, dx_iso, dy_iso, f_col, t_col, GLASS_SIDE, e_col)
        top_centers.append(bar_top)

        w_val = waters[idx] if idx < len(waters) else 0
        if w_val > 0:
            # Animate rising water fill cleanly during step_build / hook / intuition
            fill_ratio = min(1.0, progress * 1.35) if beat.beat_type in ("step_build", "hook", "intuition") else 1.0
            wh = int(w_val * unit_px * fill_ratio)
            if wh > 2:
                wt = _draw_3d_prism(
                    d, bx, stage_y_bot - bh, bar_w, wh, dx_iso, dy_iso,
                    WATER_FRONT, WATER_TOP, WATER_SIDE, (165, 243, 252, 240)
                )
                water_tops.append(wt)
            else:
                water_tops.append(bar_top)
        else:
            water_tops.append(bar_top)

    # Parabolic glowing arc + moving white orb (exact visual signature!)
    if beat.arc_from is not None and beat.arc_to is not None and 0 <= beat.arc_from < n_bars and 0 <= beat.arc_to < n_bars:
        p0 = top_centers[beat.arc_from]
        p2 = top_centers[beat.arc_to]
        ctrl = ((p0[0] + p2[0]) // 2, min(p0[1], p2[1]) - 150)
        pts = []
        steps_curve = 30
        upto = max(2, int(progress * steps_curve))
        for k in range(steps_curve + 1):
            t = k / steps_curve
            qx = int((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * p2[0])
            qy = int((1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * p2[1])
            pts.append((qx, qy))
        d.line(pts[:upto], fill=GOLD, width=5)
        ox, oy = pts[min(upto - 1, len(pts) - 1)]
        d.ellipse([ox - 20, oy - 20, ox + 20, oy + 20], fill=(255, 255, 255, 90))
        d.ellipse([ox - 11, oy - 11, ox + 11, oy + 11], fill=WHITE)

    # Pop-in numbered gold or pink-? coin tokens on top of water pockets
    if beat.coin_badges:
        sorted_keys = sorted(beat.coin_badges.keys())
        vis_coins = max(1, min(len(sorted_keys), int(math.ceil(progress * (len(sorted_keys) + 0.5)))))
        for idx, k in enumerate(sorted_keys[:vis_coins]):
            if 0 <= k < n_bars:
                cx, cy = water_tops[k]
                cy -= 26
                lbl = str(beat.coin_badges[k])
                is_q = "?" in lbl
                c_fill = PINK_Q if is_q else AMBER
                c_ring = WHITE if is_q else GOLD
                r = 22
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c_fill, outline=c_ring, width=3)
                lw = d.textlength(lbl, font=FONT_COIN)
                d.text((cx - lw / 2, cy - 12), lbl, fill=(15, 23, 42) if not is_q else WHITE, font=FONT_COIN)

    # 7. Speech-bubble icon during final challenge beat
    if beat.beat_type == "challenge":
        d.rounded_rectangle([240, 345, 360, 415], radius=18, fill=WHITE, outline=AQUA_BRIGHT, width=3)
        d.polygon([(265, 415), (295, 415), (260, 442)], fill=WHITE)
        for dx in (276, 300, 324):
            d.ellipse([dx - 5, 375, dx + 5, 385], fill=BG_OUTER)

    out = Image.alpha_composite(canvas, ov).convert("RGB")
    return out


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


_WHISPER_MODEL = None


def _align_words_to_audio(text: str, wav_path: Path, t_start: float, t_end: float) -> List[Tuple[str, float, float]]:
    """Use local faster-whisper word timestamps scaled cleanly onto the exact clean Tinglish text tokens."""
    global _WHISPER_MODEL
    words = text.strip().split()
    if not words:
        return []
    dur = max(0.4, t_end - t_start - 0.1)

    try:
        from faster_whisper import WhisperModel
        if _WHISPER_MODEL is None:
            _WHISPER_MODEL = WhisperModel("tiny", device="cpu", compute_type="int8", local_files_only=True)
        segs, _ = _WHISPER_MODEL.transcribe(str(wav_path), word_timestamps=True)
        w_times = [(w.start, w.end) for s in segs for w in (s.words or [])]
        if len(w_times) >= max(2, len(words) // 2):
            # Resample/interpolate detected speech window cleanly across our exact known word list
            s0 = w_times[0][0]
            s1 = w_times[-1][1]
            span = max(0.4, min(dur, s1 - s0))
            total_chars = max(1, sum(len(w) for w in words))
            out: List[Tuple[str, float, float]] = []
            cur = t_start + min(0.25, s0)
            for w in words:
                wd = span * (len(w) / total_chars)
                nxt = min(t_end, cur + max(0.14, wd))
                out.append((w, cur, nxt))
                cur = nxt
            return out
    except Exception as exc:
        logger.warning(f"[DSAEngine] Whisper alignment fallback to proportional timing: {exc}")

    # Clean proportional alignment fallback
    total_chars = max(1, sum(len(w) for w in words))
    out = []
    cur = t_start
    for w in words:
        wd = dur * (len(w) / total_chars)
        nxt = min(t_end, cur + max(0.15, wd))
        out.append((w, cur, nxt))
        cur = nxt
    return out


def _build_karaoke_ass(
    beat_timings: List[Tuple[DSABeatSpec, Path, float, float]],
    ass_path: Path,
) -> None:
    """Create crisp word-by-word highlighted 3-4 word ASS captions below the 3D stage ring."""
    header = """[Script Info]
Title: Top-Company DSA Karaoke Subtitles
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,52,&H0000D4FF,&H00FFFFFF,&H00140A05,&HAA080E20,-1,0,0,0,100,100,0,0,1,4,2,2,80,80,360,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: List[str] = []
    for b, mp3_p, t0, t1 in beat_timings:
        word_spans = _align_words_to_audio(b.narration_tenglish, mp3_p, t0, t1)
        if not word_spans:
            continue
        # Group into crisp 3-4 word phrases with real {\kfXX} fill sweep per word
        chunk_size = 4
        for i in range(0, len(word_spans), chunk_size):
            grp = word_spans[i:i + chunk_size]
            p_start = grp[0][1]
            p_end = grp[-1][2]
            k_parts = []
            for word, ws, we in grp:
                cs = max(12, int(round((we - ws) * 100)))
                clean_w = word.replace("{", "(").replace("}", ")").replace("—", "-").replace("–", "-")
                k_parts.append(f"{{\\kf{cs}}}{clean_w}")
            events.append(
                f"Dialogue: 0,{_fmt_ass_time(p_start)},{_fmt_ass_time(p_end)},Default,,0,0,0,,{' '.join(k_parts)}"
            )
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


async def _synthesize_voice(
    text: str,
    out_mp3: Path,
    strict_voice_pool: bool = True,
    problem_title: str = "DSA Reel",
) -> Tuple[float, str]:
    """Use Google Gemini 2.5 Pro/Flash TTS (male Charon) looping over all configured API keys.

    When strict_voice_pool=True (default for automated DSA production), if all keys
    exhaust quota or fail, raises VoicePoolExhaustedError (after triggering SMTP alert)
    so video generation and Instagram posting abort safely.
    """
    clean = text.replace("&", " and ").strip()
    style_prompt = (
        "Speak energetically, warmly, and clearly in natural Telugu-English (Tenglish) "
        "like a friendly Telugu tech mentor explaining a coding interview puzzle cleanly — "
        "keep the exact same single male voice, crisp steady pace, and clear brief pauses between paragraphs:"
    )
    model_name = getattr(settings, "gemini_tts_model", "gemini-2.5-pro-preview-tts")
    voice_name = getattr(settings, "gemini_tts_voice", "Charon")

    try:
        pool_res = await asyncio.to_thread(
            GeminiTTSProvider.synthesize_with_key_pool,
            text=clean,
            output_path=str(out_mp3),
            style_prompt=style_prompt,
            model=model_name,
            voice_name=voice_name,
            strict=strict_voice_pool,
            problem_title=problem_title,
        )
        dur = probe_audio_duration(str(out_mp3))
        if dur > 0.5:
            tag = f"gemini_tts:{pool_res['model_used']}:{pool_res['voice_used']}#key{pool_res['key_index']}"
            return dur, tag
        if strict_voice_pool:
            raise VoicePoolExhaustedError(f"Synthesized audio empty for {problem_title}.")
    except VoicePoolExhaustedError:
        raise
    except Exception as err:
        if strict_voice_pool:
            raise VoicePoolExhaustedError(str(err)) from err
        logger.warning(f"[DSAEngine] Gemini TTS pool unavailable ({err}); using non-strict Edge-TTS fallback.")

    for idx, v in enumerate(["en-IN-PrabhatNeural", "en-IN-PrabhatNeural", "en-US-AndrewNeural"]):
        try:
            comm = edge_tts.Communicate(text=clean, voice=v, rate="+12%", pitch="+0Hz")
            await comm.save(str(out_mp3))
            dur = probe_audio_duration(str(out_mp3))
            if dur > 0.5:
                return dur, f"edge_tts:{v}"
        except Exception as err:
            logger.warning(f"[DSAEngine] Edge-TTS attempt {idx + 1}/3 ({v}) failed: {err}")
            await asyncio.sleep(1.2 * (idx + 1))
    raise RuntimeError("All TTS synthesis providers failed.")


def _find_beat_split_points(
    wav_path: Path,
    total_dur: float,
    beats: List[DSABeatSpec],
    ffmpeg_bin: str,
) -> List[float]:
    """Find natural pause midpoints inside a single-speaker full-script audio file.

    Returns len(beats) + 1 monotonic timestamps [0.0, s1, ..., total_dur].
    """
    if len(beats) <= 1:
        return [0.0, total_dur]

    # Estimate proportional expected boundary times based on spoken character counts
    weights = [max(10, len((b.narration_tenglish or "").strip())) for b in beats]
    w_sum = sum(weights)
    expected: List[float] = []
    acc = 0.0
    for w in weights[:-1]:
        acc += w / w_sum
        expected.append(acc * total_dur)

    # Detect real silence pauses inside the single-speaker audio (track pause duration!)
    proc = subprocess.run(
        [ffmpeg_bin, "-i", str(wav_path), "-af", "silencedetect=noise=-30dB:d=0.22", "-f", "null", "-"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", proc.stderr or "")]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", proc.stderr or "")]
    pauses: List[Tuple[float, float]] = []
    for i, s_t in enumerate(starts):
        e_t = ends[i] if i < len(ends) else total_dur
        p_dur = e_t - s_t
        if s_t > 1.2 and e_t < total_dur - 1.2 and p_dur >= 0.22:
            pauses.append(((s_t + e_t) / 2.0, p_dur))

    # Tight proximity window + prefer longer inter-beat pauses so scenes stay 100% locked to voice
    max_drift = max(2.2, min(3.4, total_dur * 0.048))
    splits: List[float] = [0.0]
    min_gap = 3.0
    prev = 0.0
    for idx, exp_t in enumerate(expected):
        rem = len(expected) - idx - 1
        max_allowed = total_dur - (rem + 1) * min_gap
        cands = [
            (m, d) for (m, d) in pauses
            if prev + min_gap <= m <= max_allowed and abs(m - exp_t) <= max_drift
        ]
        if cands:
            chosen = min(cands, key=lambda md: abs(md[0] - exp_t) - 2.2 * min(md[1], 1.0))[0]
        else:
            chosen = max(prev + min_gap, min(max_allowed, exp_t))
        splits.append(round(chosen, 3))
        prev = chosen
    splits.append(round(total_dur, 3))
    return splits


async def render_dsa_reel(
    problem_index: int = 1,
    base_dir: Optional[Path] = None,
    reuse_cached_audio: bool = True,
    strict_voice_pool: bool = True,
    verify_passes_pre: int = 3,
    verify_passes_post: int = 2,
) -> Dict[str, Any]:
    """Render a complete 1080x1920 DSA Reel + MiniMax-H3 Package with 3x pre & 2x post checks."""
    ffmpeg_bin = get_ffmpeg_binary()
    root = get_dsa_dir(base_dir)
    pkg = get_dsa_problem(problem_index)

    # 0. Strict Pre-Render Verification Gate (checks 3x before spending API quota or rendering)
    pre_report = verify_pre_render(pkg, passes=verify_passes_pre)

    # Save H3 Shot Table, H3 Prompts, and Full JSON Package
    pkg_json_p = root / "packages" / f"dsa_{pkg.problem_index:02d}_lc{pkg.leetcode_number}.json"
    pkg_json_p.write_text(pkg.model_dump_json(indent=2), encoding="utf-8")

    h3_p = root / "video_prompts" / f"dsa_{pkg.problem_index:02d}_h3_prompts.json"
    h3_p.write_text(
        json.dumps(
            {
                "problem_index": pkg.problem_index,
                "title": pkg.title,
                "leetcode_number": pkg.leetcode_number,
                "companies": pkg.companies,
                "aspect_ratio": "9:16",
                "shot_table": [s.model_dump() for s in pkg.shot_table],
                "h3_clips": [h.model_dump() for h in pkg.h3_prompts],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    work_dir = root / "generated_videos" / f"_work_dsa_{pkg.problem_index:02d}"
    if work_dir.exists() and not reuse_cached_audio:
        shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    audio_cache_dir = root / "audio_cache"
    audio_cache_dir.mkdir(parents=True, exist_ok=True)
    cached_master = audio_cache_dir / f"dsa_{pkg.problem_index:02d}_master.m4a"
    cached_timings_p = audio_cache_dir / f"dsa_{pkg.problem_index:02d}_timings.json"
    ass_path = root / "subtitles" / f"dsa_{pkg.problem_index:02d}_lc{pkg.leetcode_number}.ass"

    if reuse_cached_audio and cached_master.exists() and cached_timings_p.exists() and ass_path.exists():
        timing_rows = json.loads(cached_timings_p.read_text(encoding="utf-8"))
        beat_by_num = {b.beat_number: b for b in pkg.beats}
        canvas_timings: List[Tuple[DSABeatSpec, float, float]] = [
            (beat_by_num[r["beat_number"]], float(r["t0"]), float(r["t1"]))
            for r in timing_rows
            if r["beat_number"] in beat_by_num
        ]
        total_dur = float(timing_rows[-1]["t1"])
        mixed_audio = cached_master
        tts_sources = ["cached_gemini_tts:gemini-2.5-flash-preview-tts:Charon"]
    else:
        # 1. SINGLE-CALL UNIFIED VOICE SYNTHESIS (100% same person's voice, tone & energy throughout!)
        beat_timings: List[Tuple[DSABeatSpec, Path, float, float]] = []
        padded_wavs: List[Path] = []
        sfx_events: List[Tuple[float, Path, float]] = []
        sfx_root = Path(settings.media_storage_dir) / "assets" / "sfx"

        full_script = "\n\n".join(b.narration_tenglish.strip() for b in pkg.beats)
        full_voice_mp3 = audio_cache_dir / f"dsa_{pkg.problem_index:02d}_full_voice.mp3"
        if reuse_cached_audio and full_voice_mp3.exists() and full_voice_mp3.stat().st_size > 4000:
            full_dur = probe_audio_duration(str(full_voice_mp3))
            tts_tag = "cached_single_voice:gemini-2.5-flash-preview-tts:Charon"
        else:
            full_dur, tts_tag = await _synthesize_voice(
                full_script,
                full_voice_mp3,
                strict_voice_pool=strict_voice_pool,
                problem_title=f"#{pkg.problem_index} {pkg.title}",
            )
        tts_sources = [tts_tag]
        logger.info(f"[DSAEngine] Single-voice master synthesized ({full_dur:.2f}s via {tts_tag})")

        # Permanent Meta 90s Reels cap safeguard: gentle pitch-preserving tempo fit if narration > 82s
        if full_dur > 82.0:
            target_voice_sec = 80.0
            tempo_ratio = min(1.22, full_dur / target_voice_sec)
            tmp_fit = full_voice_mp3.with_name(full_voice_mp3.stem + "_fit.mp3")
            fit_proc = subprocess.run(
                [ffmpeg_bin, "-y", "-i", str(full_voice_mp3), "-af", f"atempo={tempo_ratio:.4f}", "-ar", "48000", "-ac", "2", str(tmp_fit)],
                capture_output=True,
                check=False,
            )
            if fit_proc.returncode == 0 and tmp_fit.exists() and tmp_fit.stat().st_size > 4000:
                tmp_fit.replace(full_voice_mp3)
                old_dur = full_dur
                full_dur = probe_audio_duration(str(full_voice_mp3))
                logger.info(f"[DSAEngine] Tempo-fitted audio {old_dur:.2f}s -> {full_dur:.2f}s (atempo={tempo_ratio:.3f}) to stay safely under Meta 90s cap.")

        split_pts = _find_beat_split_points(full_voice_mp3, full_dur, pkg.beats, ffmpeg_bin)
        t_cur = 0.0
        for i, b in enumerate(pkg.beats):
            s0, s1 = split_pts[i], split_pts[i + 1]
            seg_dur = round(max(2.0, s1 - s0), 3)
            mp3_p = audio_cache_dir / f"dsa_{pkg.problem_index:02d}_beat_{b.beat_number:02d}.mp3"
            subprocess.run(
                [ffmpeg_bin, "-y", "-ss", f"{s0:.3f}", "-i", str(full_voice_mp3), "-t", f"{seg_dur:.3f}", "-ar", "48000", "-ac", "2", str(mp3_p)],
                capture_output=True,
                check=True,
            )
            b_dur = round(max(3.6, seg_dur + 0.35), 2)
            pad_wav = work_dir / f"beat_{b.beat_number:02d}_pad.wav"
            subprocess.run(
                [ffmpeg_bin, "-y", "-i", str(mp3_p), "-af", f"apad=whole_dur={b_dur}", "-ar", "48000", "-ac", "2", str(pad_wav)],
                capture_output=True,
                check=True,
            )
            padded_wavs.append(pad_wav)
            beat_timings.append((b, mp3_p, t_cur, t_cur + b_dur))

            if b.sfx:
                sfx_file = sfx_root / f"{b.sfx}.wav"
                if b.beat_type == "wrong_guess":
                    tick_p = sfx_root / "ticking_countdown.wav"
                    buzz_p = sfx_root / "buzzer.wav"
                    if tick_p.exists():
                        sfx_events.append((t_cur + 0.2, tick_p, 0.22))
                    if buzz_p.exists():
                        sfx_events.append((t_cur + b_dur * 0.42, buzz_p, 0.26))
                elif sfx_file.exists():
                    sfx_events.append((t_cur + 0.35, sfx_file, 0.24))
                    if b.beat_type == "step_build" and (sfx_root / "pop.wav").exists():
                        for k in range(1, min(4, len(b.coin_badges) or 3)):
                            sfx_events.append((t_cur + 0.35 + k * (b_dur / 5.0), sfx_root / "pop.wav", 0.22))

            t_cur += b_dur

        total_dur = t_cur
        cached_timings_p.write_text(
            json.dumps([{"beat_number": b.beat_number, "t0": round(t0, 3), "t1": round(t1, 3)} for b, _, t0, t1 in beat_timings], indent=2),
            encoding="utf-8",
        )
        canvas_timings = [(b, t0, t1) for b, _, t0, t1 in beat_timings]

        # 2. Mix Voiceover + Synced SFX + Ducked Viral BGM
        concat_txt = work_dir / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in padded_wavs), encoding="utf-8")
        voice_wav = work_dir / "voice_full.wav"
        subprocess.run([ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(voice_wav)], capture_output=True, check=True)

        music_pool = Path(settings.media_storage_dir) / "assets" / "music_pool"
        tracks = sorted(music_pool.glob("*.mp3"))
        bg_music = tracks[(problem_index - 1) % len(tracks)] if tracks else (Path(settings.media_storage_dir) / "assets" / "lofi_bg_music.mp3")

        inputs = ["-i", str(voice_wav)]
        filter_parts = ["[0:a]aresample=48000,volume=1.35[voice]"]
        mix_labels = ["[voice]"]
        idx_in = 1

        if bg_music and bg_music.exists():
            inputs += ["-stream_loop", "-1", "-i", str(bg_music)]
            filter_parts.append(f"[{idx_in}:a]aresample=48000,volume=0.08[bgm]")
            mix_labels.append("[bgm]")
            idx_in += 1

        for s_ts, s_path, s_vol in sfx_events[:10]:
            ms = int(round(s_ts * 1000))
            inputs += ["-i", str(s_path)]
            filter_parts.append(f"[{idx_in}:a]aresample=48000,adelay={ms}|{ms},volume={s_vol}[sfx{idx_in}]")
            mix_labels.append(f"[sfx{idx_in}]")
            idx_in += 1

        filter_parts.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0[out]")
        subprocess.run(
            [
                ffmpeg_bin, "-y", *inputs,
                "-filter_complex", ";".join(filter_parts),
                "-map", "[out]", "-t", f"{total_dur:.2f}",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                str(cached_master),
            ],
            capture_output=True,
            check=True,
        )
        mixed_audio = cached_master
        _build_karaoke_ass(beat_timings, ass_path)

    # 3. Render True Continuous 30 FPS Studio Motion Graphics in Chromium Canvas
    from backend.app.dsa.canvas_renderer import render_30fps_canvas_video
    raw_vid = work_dir / "silent.mp4"
    await asyncio.to_thread(render_30fps_canvas_video, pkg, canvas_timings, raw_vid)
    gc.collect()

    # Extract crisp anchor keyframe <Picture 1> directly from 30fps studio render
    anchor_png = root / "keyframes" / f"dsa_{pkg.leetcode_number:03d}_anchor_frame.png"
    subprocess.run([ffmpeg_bin, "-y", "-ss", "2.5", "-i", str(raw_vid), "-vframes", "1", str(anchor_png)], capture_output=True, check=True)

    # 5. Burn Karaoke Subtitles + Mux Mixed Audio (low-RAM threads=1 + safe retry)
    out_mp4 = root / "generated_videos" / f"dsa_{pkg.problem_index:02d}_lc{pkg.leetcode_number}.mp4"
    ass_esc = ass_path.resolve().as_posix().replace(":", "\\:")
    mux_cmd = [
        ffmpeg_bin, "-y", "-filter_threads", "1", "-filter_complex_threads", "1",
        "-i", str(raw_vid), "-i", str(mixed_audio),
        "-vf", f"ass='{ass_esc}'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(out_mp4),
    ]
    mux = None
    for attempt in range(2):
        mux = subprocess.run(mux_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if mux.returncode == 0:
            break
        logger.warning(f"[DSAEngine] FFmpeg mux retry {attempt + 1}/2 after transient failure...")
        gc.collect()
        await asyncio.sleep(1.5)
    if mux is None or mux.returncode != 0:
        raise RuntimeError(f"FFmpeg DSA mux failed: {(mux.stderr if mux else '')[-800:]}")

    shutil.rmtree(work_dir, ignore_errors=True)
    probe = probe_video_stream(str(out_mp4))
    size_mb = round(out_mp4.stat().st_size / (1024 * 1024), 2)
    logger.info(f"[DSAEngine] Rendered {out_mp4.name} ({size_mb} MB, {probe.get('duration')}s, {probe.get('width')}x{probe.get('height')})")

    res_payload = {
        "problem_index": pkg.problem_index,
        "leetcode_number": pkg.leetcode_number,
        "title": pkg.title,
        "video_path": str(out_mp4),
        "subtitle_path": str(ass_path),
        "anchor_keyframe_path": str(anchor_png),
        "h3_prompts_path": str(h3_p),
        "package_path": str(pkg_json_p),
        "duration_seconds": probe.get("duration", round(total_dur, 2)),
        "resolution": f"{probe.get('width', WIDTH)}x{probe.get('height', HEIGHT)}",
        "fps": probe.get("fps", 30.0),
        "size_mb": size_mb,
        "tts_sources": sorted(set(tts_sources)),
    }

    # 6. Strict Post-Render Verification Gate (checks 2x on MP4, audio volume, ASS captions, keyframes & QC)
    post_report = await verify_post_render(pkg, res_payload, passes=verify_passes_post, base_dir=root)
    res_payload["pre_verified"] = True
    res_payload["post_verified"] = True
    res_payload["verification_report"] = {"pre": pre_report, "post": post_report}
    return res_payload
