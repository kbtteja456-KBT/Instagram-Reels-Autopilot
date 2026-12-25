"""MiniMax-H3 Skill Compiler for DSA Animated Explainers.

Implements the specifications from:
- third_party/MiniMax-H3-main/.agents/skills/h3-prompt-writing/SKILL.md
- third_party/MiniMax-H3-main/.agents/skills/h3-prompt-writing/references/base-en.txt
- third_party/MiniMax-H3-main/.agents/skills/h3-prompt-writing/references/ref-en.txt
- third_party/MiniMax-H3-main/skills/3d-animation-short-generator/SKILL.md
"""

from typing import List

from backend.app.dsa.models import DSABeatSpec, DSAShotRow
from backend.app.providers.video.minimax_h3 import H3ScenePrompt

SAPPHIRE_3D_STUDIO_ANCHOR = (
    "a deep midnight-sapphire radial studio backdrop with drifting micro-particles, faint floating code brackets "
    "(< />, {}, []), a glowing cyan elliptical floor spotlight ring, and sleek translucent 3D frosted-glass blocks"
)


def build_dsa_shot_table(
    title: str,
    companies: List[str],
    beats: List[DSABeatSpec],
) -> List[DSAShotRow]:
    """Generate a standardized 6-column shot table (per 3d-animation-short-generator SKILL.md)."""
    rows: List[DSAShotRow] = []
    comp_txt = " / ".join(companies[:3])
    for b in beats:
        dur = max(4.0, round(b.duration_sec, 1))
        if b.beat_type == "hook":
            cam = "Push In with small amplitude at slow speed"
            desc = (
                f"[0s-{dur/2:.1f}s] 3D frosted-glass stage reveals '{title}' under top pill '{comp_txt}'; "
                f"[{dur/2:.1f}s-{dur:.1f}s] glowing cyan spotlight intensifies across the isometric array."
            )
        elif b.beat_type == "wrong_guess":
            cam = "Static Shot with brief micro shake on wrong badges"
            desc = (
                f"[0s-{dur*0.45:.1f}s] Countdown ticks over option pills {b.wrong_badges}; "
                f"[{dur*0.45:.1f}s-{dur:.1f}s] bright crimson X slashes strike wrong guesses and red alert badge flashes."
            )
        elif b.beat_type in ("step_build", "intuition"):
            cam = "Static Shot with gentle 2.5D orb tracking arc"
            desc = (
                f"[0s-{dur:.1f}s] Glowing white orb arcs cleanly to active indices {b.active_indices}, "
                f"illuminating translucent 3D pillars and dropping numbered gold/cyan badges {list(b.coin_badges.values())}."
            )
        elif b.beat_type == "code_drop":
            cam = "Push In slightly toward upper macOS Python editor"
            desc = (
                f"[0s-{dur:.1f}s] Rounded dark editor '{b.code_filename}' slides above the 3D stage; "
                f"blinking gold cursor highlights active lines {b.active_code_lines}."
            )
        else:
            cam = "Pull Out with small amplitude revealing full challenge stage"
            desc = (
                f"[0s-{dur:.1f}s] New challenge stage appears with pink '?' markers and glowing 'COMMENT ONE NUMBER' pill."
            )

        sfx_desc = b.sfx or "soft studio pop and ambient electronic pulse"
        rows.append(
            DSAShotRow(
                shot_id=f"Shot_{b.beat_number:02d}_{b.beat_type}",
                duration_sec=dur,
                visual_focus=b.title_highlight or b.title_top or title,
                shot_description=desc,
                camera_motion=cam,
                audio_and_sfx=f"Tinglish mentor voiceover + SFX ({sfx_desc})",
            )
        )
    return rows


def build_dsa_h3_prompts(
    title: str,
    leetcode_number: int,
    companies: List[str],
    beats: List[DSABeatSpec],
) -> List[H3ScenePrompt]:
    """Compile strictly H3-compliant 4-15s T2VA (Shot 1) and Ref2VA (Shots 2+) prompts."""
    prompts: List[H3ScenePrompt] = []
    comp_label = " • ".join(companies[:3]).upper()

    for idx, b in enumerate(beats):
        clip_dur = max(4, min(15, int(round(b.duration_sec))))
        half_t = f"00:{clip_dur / 2:06.3f}"
        head_txt = (b.title_highlight or b.title_top or title).replace('"', "'")[:70]

        if b.beat_type == "hook":
            s1 = (
                f"Cinematic 3D-animated motion graphics, medium wide vertical 9:16 shot framing {SAPPHIRE_3D_STUDIO_ANCHOR}. "
                f"Upper pill badges read \"PYTHON DECODED • DSA SERIES\" and \"{comp_label}\" above glowing 3D text reading \"{head_txt}\". "
                f"Translucent frosted-blue 3D pillars rest on the cyan floor ellipse. The camera pushes in with small amplitude at slow speed."
            )
            s2 = (
                f"the camera cuts to a closer front three-quarter angle as bright cyan energy shimmers inside the 3D glass columns."
            )
            sfx = "Soft electronic sub-bass pulse followed by a crisp glass chime over quiet studio ambience."
        elif b.beat_type == "wrong_guess":
            wrong_str = ", ".join(b.wrong_badges[:2]) if b.wrong_badges else "WRONG"
            s1 = (
                f"Clean 3D-animated UI visualization in {SAPPHIRE_3D_STUDIO_ANCHOR}. "
                f"Two glowing pill badges reading \"{wrong_str}\" hover above the translucent 3D staircase. "
                f"The camera holds a static shot as a crisp countdown rhythm pulses around the rim."
            )
            s2 = (
                f"bright crimson X strokes flash across \"{wrong_str}\" as an amber warning banner reading \"{head_txt}\" locks in and the camera shakes slightly."
            )
            sfx = "Crisp mechanical clock ticks transition into a sharp descending buzzer tone."
        elif b.beat_type in ("step_build", "intuition"):
            coins = ", ".join(str(v) for v in list(b.coin_badges.values())[:5])
            s1 = (
                f"Clean 3D-animated algorithm visualization in {SAPPHIRE_3D_STUDIO_ANCHOR}. "
                f"A luminous white orb traces a smooth golden parabolic arc across the frosted-blue 3D pillars labeled \"{head_txt}\". "
                f"The camera holds a static shot keeping all glowing 3D glass columns crisp."
            )
            s2 = (
                f"glowing golden and cyan circular tokens labeled \"{coins}\" pop smoothly onto each illuminated pillar as cyan highlights pulse upward."
            )
            sfx = "Crisp bubble pops sound sequentially for each appearing token over subtle studio ambience."
        elif b.beat_type == "code_drop":
            first_code = (b.code_lines[0] if b.code_lines else f"def solve_{leetcode_number}():").replace('"', "'")
            s1 = (
                f"3D-animated tech UI composite in {SAPPHIRE_3D_STUDIO_ANCHOR}. "
                f"A dark matte macOS-style rounded Python code window titled \"{b.code_filename}\" glides downward smoothly above the glowing 3D pillars, "
                f"displaying sharp monospace Python syntax starting with \"{first_code}\"."
            )
            s2 = (
                f"the camera pushes in with small amplitude at slow speed while an amber typing cursor illuminates the core algorithm lines."
            )
            sfx = "Soft tactile mechanical keyboard clicks sync with appearing code lines over quiet room tone."
        else:
            s1 = (
                f"Clean 3D-animated outro stage in {SAPPHIRE_3D_STUDIO_ANCHOR}. "
                f"Bold silver-white kinetic headline reading \"{head_txt}\" sits above a speech-bubble icon and glowing cyan pill reading \"COMMENT ONE NUMBER\"."
            )
            s2 = (
                f"the camera pulls out with small amplitude at slow speed as pulsing pink question-mark discs glow on the 3D pillars."
            )
            sfx = "Warm triumphant ding chime resolves cleanly as ambient sparkles fade softly."

        music = "Clean modern tech-synth groove with muted bass pluck at 105 BPM, kept subtle beneath narration."

        if idx == 0:
            prompt_text = (
                f"integrated_multimodal_description: [Shot 1] {s1} "
                f"[Shot 2] At {half_t}, {s2}\n\n"
                f"overall_soundscape: {sfx}\n\n"
                f"non_diegetic_music: {music}"
            )
            mode = "T2VA"
            refs: List[str] = []
        else:
            prompt_text = (
                f"subject_definitions:\n"
                f"<Subject 1> is the midnight-sapphire studio with floating code glyphs and cyan spotlight ellipse from <Picture 1>.\n"
                f"<Subject 2> is the translucent frosted-blue 3D isometric stage aesthetic shown in <Picture 1>.\n\n"
                f"summary:\n"
                f"[reference generation] Vertical 9:16 DSA clip for LeetCode #{leetcode_number} ({title}) preserving <Subject 1> and <Subject 2> visual continuity.\n\n"
                f"retention_analysis:\n"
                f"<Subject 1> (appears in [Shot 1], [Shot 2]): fully_preserved - midnight sapphire backdrop and floor ring remain identical.\n"
                f"<Subject 2> (appears in [Shot 1], [Shot 2]): fully_preserved - frosted-blue 3D glass material and gold/cyan accents stay consistent.\n\n"
                f"detailed_description:\n"
                f"The target video maintains a sleek 3D frosted-glass tech explainer look with crisp typography.\n"
                f"[Shot 1] <Subject 1> and <Subject 2> frame the scene; {s1}\n"
                f"[Shot 2] At {half_t}, {s2}\n\n"
                f"overall_soundscape:\n"
                f"{sfx}\n\n"
                f"non_diegetic_music:\n"
                f"{music}"
            )
            mode = "Ref2VA"
            refs = [f"dsa_{leetcode_number:03d}_anchor_frame.png"]

        prompts.append(
            H3ScenePrompt(
                scene_number=b.beat_number,
                clip_duration_sec=clip_dur,
                mode=mode,
                aspect_ratio="9:16",
                resolution="768P",
                prompt_text=prompt_text,
                reference_assets=refs,
            )
        )
    return prompts
