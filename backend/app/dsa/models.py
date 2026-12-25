"""Data models for the Top-Company DSA Daily Video Automation Engine."""

from datetime import datetime, timezone
from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from backend.app.providers.video.minimax_h3 import H3ScenePrompt


class DSAShotRow(BaseModel):
    """Standardized 6-column Shot Plan aligned with MiniMax-H3 3d-animation-short-generator skill."""

    shot_id: str
    duration_sec: float
    visual_focus: str
    shot_description: str
    camera_motion: str
    audio_and_sfx: str


class DSABeatSpec(BaseModel):
    """One synchronized visual + voice + SFX beat inside a 1080x1920 DSA explainer video."""

    beat_number: int
    beat_type: str  # "hook", "wrong_guess", "step_build", "code_drop", "complexity", "challenge"
    duration_sec: float = 8.0
    title_top: str = ""
    title_highlight: str = ""
    pill_badges: List[str] = Field(default_factory=list)
    wrong_badges: List[str] = Field(default_factory=list)  # Crossed out in bright red X
    equation_badges: List[str] = Field(default_factory=list)  # e.g. ["3 = 2 + 1"] or ["L=0, R=11", "Water = 6"]
    visual_mode: str = "water_bars"
    array_values: List[int] = Field(default_factory=list)
    visual_labels: List[str] = Field(default_factory=list)
    active_indices: List[int] = Field(default_factory=list)
    water_levels: List[int] = Field(default_factory=list)
    coin_badges: Dict[int, str] = Field(default_factory=dict)  # step index -> badge label
    arc_from: Optional[int] = None
    arc_to: Optional[int] = None
    expected_output: str = ""
    code_filename: str = "solution.py"
    code_lines: List[str] = Field(default_factory=list)
    active_code_lines: List[int] = Field(default_factory=list)
    show_code_card: bool = False
    sfx: Optional[str] = None  # pop, ticking_countdown, buzzer, success_ding, chime, keyboard, whoosh
    narration_tenglish: str = ""


class DSAProblemPackage(BaseModel):
    """Complete production specification for a single Top-Company DSA Reel (2 per day)."""

    problem_index: int  # 1..14+
    slot_day: int  # Day 1, Day 2, ...
    slot_number: int  # 1 (07:00 IST) or 2 (18:00 IST)
    leetcode_number: int
    leetcode_url: str = ""
    title: str
    difficulty: str  # Easy, Medium, Hard
    companies: List[str]
    pattern: str
    visual_mode: str = "water_bars"
    expected_output: str = ""
    sample_input_repr: str = ""
    sample_python_call: str = ""
    challenge_python_call: str = ""
    series_badge: str = "PYTHON DECODED • DSA SERIES"
    problem_statement_simple: str
    intuition_summary: str
    time_complexity: str
    space_complexity: str
    python_code: str
    challenge_question: str
    challenge_answer: str
    comment_keyword: str
    instagram_caption: str
    beats: List[DSABeatSpec] = Field(default_factory=list)
    shot_table: List[DSAShotRow] = Field(default_factory=list)
    h3_prompts: List[H3ScenePrompt] = Field(default_factory=list)


class DSAOperationalState(BaseModel):
    """Persistent operational state per DSA problem Reel."""

    problem_index: int
    leetcode_number: int
    title: str
    slot_day: int
    slot_number: int
    companies: List[str] = Field(default_factory=list)
    video_status: str = "PENDING"  # PENDING, GENERATED, FAILED
    video_path: Optional[str] = None
    subtitle_path: Optional[str] = None
    preview_keyframe_path: Optional[str] = None
    h3_prompts_path: Optional[str] = None
    approved_for_publish: bool = False
    publish_status: str = "DRAFT"  # DRAFT, APPROVED, PUBLISHED, FAILED
    instagram_media_id: Optional[str] = None
    instagram_url: Optional[str] = None
    published_at: Optional[str] = None
    duration_seconds: float = 0.0
    tts_source: Optional[str] = None
    pre_verified: bool = False
    post_verified: bool = False
    verification_report: Optional[Dict] = None
    last_error: Optional[str] = None
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
