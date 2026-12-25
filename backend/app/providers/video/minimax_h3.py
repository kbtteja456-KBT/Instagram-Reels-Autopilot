"""MiniMax H3 Prompt Composer and Official Open Platform API Client.

Strictly follows the MiniMax H3 Prompt Writing specification from:
- third_party/MiniMax-H3-main/.agents/skills/h3-prompt-writing/SKILL.md
- third_party/MiniMax-H3-main/.agents/skills/h3-prompt-writing/references/base-en.txt
- third_party/MiniMax-H3-main/.agents/skills/h3-prompt-writing/references/ref-en.txt

Key H3 technical constraints enforced here:
- Clip duration: 4 to 15 seconds per generated clip (never 60s in a single call).
- Aspect ratio: 9:16 vertical for Instagram Reels.
- Resolution: 768P base (2K optional via H3-Regenerate-2K).
- Consistent brand identity: Dark forest-green studio with subtle glowing technical grid,
  warm yellow (#FACC15) and emerald green (#22C55E) accents, clean typography.
"""

import asyncio
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
import httpx

from pydantic import BaseModel, Field
from backend.app.core.logging import logger


class SceneVisualSpec(BaseModel):
    scene_number: int
    label: str
    duration_sec: float
    visual_type: str
    on_screen_text: str
    secondary_text: str = ""
    subtitle_text: str = ""
    narration_tenglish: str = ""
    code_lines: List[str] = Field(default_factory=list)
    highlight_lines: List[int] = Field(default_factory=list)
    terminal_output: List[str] = Field(default_factory=list)
    diagram_title: Optional[str] = None
    diagram_nodes: List[str] = Field(default_factory=list)


class H3ScenePrompt(BaseModel):
    scene_number: int
    clip_duration_sec: int = Field(ge=4, le=15)
    mode: str = "T2VA"
    aspect_ratio: str = "9:16"
    resolution: str = "768P"
    prompt_text: str
    reference_assets: List[str] = Field(default_factory=list)


BRAND_STUDIO_ANCHOR = (
    "a sleek dark forest-green educational coding studio with a subtle glowing technical grid across the backdrop, "
    "clean matte-dark desk surface, warm amber-yellow and emerald-green rim lighting, and crisp modern typography"
)


class MiniMaxH3PromptBuilder:
    """Builds spec-compliant MiniMax H3 prompts (T2VA, I2VA, FL2VA, Ref2VA) for 9:16 Reels."""

    @staticmethod
    def clamp_duration(duration_sec: float) -> int:
        """Clamp individual H3 clip duration into the supported 4-15s range."""
        return max(4, min(15, int(round(duration_sec))))

    @classmethod
    def build_scene_prompt(
        cls,
        day_code: str,
        topic_name: str,
        scene: SceneVisualSpec,
        use_ref2va: bool = False,
        reference_image_label: Optional[str] = None,
    ) -> H3ScenePrompt:
        """Compose a single H3-compliant scene prompt (4-15s) matching base-en.txt or ref-en.txt."""
        clip_dur = cls.clamp_duration(scene.duration_sec)
        half_t = f"00:{clip_dur / 2:06.3f}"
        badge_text = f"{day_code}/30" if day_code != "DAY 00" else "DAY 00/30"
        short_screen = scene.on_screen_text.replace('"', "'").strip()[:90]

        if scene.visual_type == "hook_card":
            shot1_action = (
                f"frames a vertical 9:16 educational tech setup in {BRAND_STUDIO_ANCHOR}. "
                f"A bright yellow holographic header badge reading \"{badge_text}\" and \"{short_screen}\" "
                f"illuminates the upper-center frame above a dark glass coding monitor. "
                f"The camera pushes in with small amplitude at slow speed toward the monitor as subtle grid lines pulse emerald green."
            )
            shot2_action = (
                f"the camera cuts to a closer front angle of the glowing glass monitor as kinetic yellow accent particles "
                f"highlight the title \"{topic_name}\"."
            )
            sfx = "A crisp digital chime marks the title reveal over quiet studio room tone and soft electronic grid ambience."
        elif scene.visual_type == "concept_diagram":
            nodes_desc = ", ".join(scene.diagram_nodes[:4]) if scene.diagram_nodes else topic_name
            shot1_action = (
                f"2D-animated educational motion graphics over {BRAND_STUDIO_ANCHOR}. "
                f"Clean emerald-green and white vector diagram cards labeled \"{short_screen}\" materialize sequentially, "
                f"connected by glowing yellow directional arrows illustrating {nodes_desc}. "
                f"The camera holds a static shot so the technical text stays razor-sharp."
            )
            shot2_action = (
                f"the camera zooms in with small amplitude at slow speed onto the highlighted core concept node while a glowing yellow border pulses around it."
            )
            sfx = "Soft mechanical clicks and subtle whooshes accompany each diagram card sliding into position over low studio ambience."
        elif scene.visual_type == "code_walkthrough":
            first_line = (scene.code_lines[0] if scene.code_lines else "print('Hello Python')").replace('"', "'")
            shot1_action = (
                f"clean 2D motion-graphics screen view in {BRAND_STUDIO_ANCHOR}. "
                f"A dark-emerald rounded code editor window displays crisp syntax-highlighted Python code reading \"{first_line}\" "
                f"with yellow keywords and mint-green strings while a header tag shows \"{badge_text}\". "
                f"The camera pushes in with small amplitude at slow speed toward the active code line."
            )
            shot2_action = (
                f"the camera holds a steady close-up on the editor window as a bright yellow highlight bar glides down to the next line of Python code."
            )
            sfx = "Crisp mechanical keyboard typing sounds follow each appearing code token over subtle ambient room tone."
        elif scene.visual_type == "terminal_demo":
            out_line = (scene.terminal_output[0] if scene.terminal_output else "Success").replace('"', "'")
            shot1_action = (
                f"clean 2D motion-graphics view in {BRAND_STUDIO_ANCHOR}. "
                f"A dark slate terminal panel below the code editor executes the Python script, displaying bright emerald-green output reading \"{out_line}\". "
                f"The camera holds a static shot with crisp focus on the terminal cursor."
            )
            shot2_action = (
                f"the camera zooms in with small amplitude at slow speed on the green terminal output badge as a subtle yellow checkmark lights up beside it."
            )
            sfx = "A single Enter keystroke click is followed by a clean emerald success chime and quiet studio ambience."
        else:  # assignment_cta
            shot1_action = (
                f"2D-animated educational outro card in {BRAND_STUDIO_ANCHOR}. "
                f"A bold yellow-bordered card reading \"{short_screen}\" sits centered in the vertical safe zone above an animated comment-prompt pill. "
                f"The camera pulls out with small amplitude at slow speed to reveal the full \"{badge_text}\" progress bar."
            )
            shot2_action = (
                f"the camera holds a static shot as the yellow call-to-action pill pulses gently in emerald green and gold."
            )
            sfx = "An uplifting warm marimba ding plays once over soft studio ambience as the CTA card locks into place."

        music_line = (
            "Soft lo-fi electronic marimba and muted synth pulse at a steady 95 BPM, "
            "kept low in volume beneath the voiceover with a gentle fade at the end."
        )

        if use_ref2va:
            # Strict 6-section full-reference Ref2VA format (references/ref-en.txt)
            ref_pic = reference_image_label or "<Picture 1>"
            prompt_text = (
                f"subject_definitions:\n"
                f"<Subject 1> is the dark forest-green educational studio backdrop with subtle glowing grid lines from {ref_pic}.\n"
                f"<Subject 2> is the crisp yellow-and-emerald Python code & terminal UI theme shown in {ref_pic}.\n\n"
                f"summary:\n"
                f"[reference generation] The target 9:16 vertical clip presents {day_code} ({topic_name}) in <Subject 1> using <Subject 2> for visual continuity across the 30-day series.\n\n"
                f"retention_analysis:\n"
                f"<Subject 1> (appears in [Shot 1], [Shot 2]): fully_preserved - dark forest-green palette and technical grid remain consistent.\n"
                f"<Subject 2> (appears in [Shot 1], [Shot 2]): fully_preserved - yellow/emerald accent palette, typography, and safe-zone layout are maintained.\n\n"
                f"detailed_description:\n"
                f"The target video uses a crisp 2D educational motion-graphics style with high-contrast dark-green and yellow studio lighting.\n"
                f"[Shot 1] The scene opens with <Subject 1> and <Subject 2>, and {shot1_action}\n"
                f"[Shot 2] At {half_t}, {shot2_action}\n\n"
                f"overall_soundscape:\n"
                f"{sfx}\n\n"
                f"non_diegetic_music:\n"
                f"{music_line}"
            )
            mode = "Ref2VA"
            refs = ["brand_style_reference_frame.png"]
        else:
            # Strict T2VA format (references/base-en.txt)
            prompt_text = (
                f"integrated_multimodal_description: [Shot 1] 2D-animated, educational motion graphics, {shot1_action} "
                f"[Shot 2] At {half_t}, {shot2_action}\n\n"
                f"overall_soundscape: {sfx}\n\n"
                f"non_diegetic_music: {music_line}"
            )
            mode = "T2VA"
            refs = []

        return H3ScenePrompt(
            scene_number=scene.scene_number,
            clip_duration_sec=clip_dur,
            mode=mode,
            aspect_ratio="9:16",
            resolution="768P",
            prompt_text=prompt_text,
            reference_assets=refs,
        )

    @classmethod
    def build_lesson_prompts(
        cls,
        day_code: str,
        topic_name: str,
        scenes: List[SceneVisualSpec],
    ) -> List[H3ScenePrompt]:
        """Generate coordinated multi-clip H3 prompts for all scenes in a lesson."""
        prompts: List[H3ScenePrompt] = []
        for idx, sc in enumerate(scenes):
            # Scene 1 uses T2VA to establish look; subsequent scenes can use Ref2VA for strict brand consistency
            use_ref = idx > 0
            prompts.append(
                cls.build_scene_prompt(
                    day_code=day_code,
                    topic_name=topic_name,
                    scene=sc,
                    use_ref2va=use_ref,
                    reference_image_label="<Picture 1>",
                )
            )
        return prompts


class MiniMaxH3Client:
    """Official MiniMax H3 Open Platform API Client (/v2/video_generation)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("MINIMAX_API_KEY", "")
        self.api_base = (api_base or os.getenv("MINIMAX_API_BASE", "https://api.minimax.io")).rstrip("/")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and not self.api_key.startswith("mock_"))

    async def generate_clip(
        self,
        prompt_spec: H3ScenePrompt,
        output_path: Path,
        poll_interval: int = 8,
        max_wait_sec: int = 240,
    ) -> Dict[str, Any]:
        """Submit a 4-15s clip to MiniMax H3 API and download the MP4 if API key is configured."""
        if not self.is_configured:
            return {
                "status": "SKIPPED_NO_API_KEY",
                "message": "MINIMAX_API_KEY not configured; using deterministic local 9:16 renderer with H3 prompt specs saved.",
                "prompt_mode": prompt_spec.mode,
                "duration": prompt_spec.clip_duration_sec,
            }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "MiniMax-H3",
            "content": [{"type": "text", "text": prompt_spec.prompt_text}],
            "resolution": prompt_spec.resolution,
            "duration": prompt_spec.clip_duration_sec,
            "ratio": prompt_spec.aspect_ratio,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(f"{self.api_base}/v2/video_generation", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            task_id = data.get("task_id")
            if not task_id:
                raise RuntimeError(f"MiniMax H3 did not return task_id: {data}")

            logger.info(f"[MiniMaxH3] Submitted task {task_id} (Scene {prompt_spec.scene_number}, {prompt_spec.clip_duration_sec}s)")

            elapsed = 0
            while elapsed < max_wait_sec:
                await asyncio.sleep(poll_interval)
                elapsed += poll_interval
                q = await client.get(f"{self.api_base}/v2/query/video_generation/{task_id}", headers=headers)
                q.raise_for_status()
                q_data = q.json()
                task_info = q_data.get("task", {})
                status = str(task_info.get("status", "")).lower()
                if status in ("succeeded", "completed", "success"):
                    video_url = task_info.get("content", {}).get("url")
                    if not video_url:
                        raise RuntimeError(f"MiniMax H3 task {task_id} succeeded without video URL: {q_data}")
                    dl = await client.get(video_url, follow_redirects=True, timeout=120.0)
                    dl.raise_for_status()
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    output_path.write_bytes(dl.content)
                    return {"status": "COMPLETED", "task_id": task_id, "file_path": str(output_path)}
                if status in ("failed", "error"):
                    raise RuntimeError(f"MiniMax H3 task {task_id} failed: {q_data}")

        raise TimeoutError(f"MiniMax H3 task {task_id} timed out after {max_wait_sec}s")
