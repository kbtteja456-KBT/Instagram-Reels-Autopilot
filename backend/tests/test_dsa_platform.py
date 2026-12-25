"""Comprehensive tests for 60 Top-Company DSA Problems, Brevo Alerts, Comment-to-DM & Voice Key Pool."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from backend.app.dsa.alerts import VoicePoolExhaustedError, send_voice_exhausted_email
from backend.app.dsa.comment_dm import DSACommentDMService
from backend.app.dsa.curriculum import get_all_dsa_problems
from backend.app.dsa.scheduler import DSADailyScheduler
from backend.app.dsa.storage import DSAStore
from backend.app.dsa.validator import SUPPORTED_VISUAL_MODES, verify_pre_render
from backend.app.providers.tts.gemini_tts_provider import GeminiTTSProvider


def test_all_60_dsa_problems_zero_faang_leetcode_urls_and_exact_cta():
    problems = get_all_dsa_problems()
    assert len(problems) == 60
    for pkg in problems:
        report = verify_pre_render(pkg, passes=3)
        assert report["passed"] is True
        assert report["passes_completed"] == 3
        assert pkg.visual_mode in SUPPORTED_VISUAL_MODES
        assert pkg.comment_keyword == "PDF"
        assert pkg.leetcode_url.startswith("https://leetcode.com/problems/")
        assert pkg.beats[0].array_values != [2, 5, 3, 7, 4, 8, 6]


def test_brevo_alert_sent_via_http_api_without_smtp(tmp_path: Path):
    fake_resp = MagicMock()
    fake_resp.status_code = 201
    fake_resp.json.return_value = {"messageId": "<brevo-test-123>"}

    with patch("backend.app.dsa.alerts.settings.brevo_api_key", "xkeysib-test"), patch(
        "backend.app.dsa.alerts.settings.brevo_sender_email", "bot@example.com"
    ), patch("backend.app.dsa.alerts.settings.alert_email_to", "owner@example.com"), patch(
        "backend.app.dsa.alerts.httpx.post", return_value=fake_resp
    ) as mock_post:
        res = send_voice_exhausted_email(
            problem_title="#02 Container With Most Water",
            error_details=["Key #1: 429 RESOURCE_EXHAUSTED"],
            attempted_keys_count=1,
        )

    assert res["email_sent"] is True
    assert res["provider"] == "brevo"
    assert mock_post.called
    assert mock_post.call_args.args[0] == "https://api.brevo.com/v3/smtp/email"


def test_gemini_tts_key_pool_rotates_and_succeeds_on_fallback_key(tmp_path: Path):
    GeminiTTSProvider._pro_exhausted_keys.clear()
    GeminiTTSProvider._flash_exhausted_keys.clear()
    out_mp3 = tmp_path / "voice.mp3"

    calls = []

    def fake_synthesize_sync(self, text: str, output_path: str, style_prompt: str = "") -> str:
        calls.append(self.api_key)
        if self.api_key in ("key_one", "key_two"):
            raise RuntimeError("429 RESOURCE_EXHAUSTED PerDay quota hit")
        Path(output_path).write_bytes(b"FAKE_AUDIO_DATA" * 100)
        self.last_used_model = "gemini-2.5-pro-preview-tts"
        return output_path

    with patch.object(GeminiTTSProvider, "synthesize_sync", fake_synthesize_sync):
        res = GeminiTTSProvider.synthesize_with_key_pool(
            text="Hi friends test",
            output_path=str(out_mp3),
            keys=["key_one", "key_two", "key_three"],
            strict=True,
            problem_title="Test #01",
        )

    assert calls == ["key_one", "key_two", "key_three"]
    assert res["key_index"] == 3
    assert out_mp3.exists()


def test_gemini_tts_key_pool_all_fail_triggers_alert_and_halts(tmp_path: Path):
    out_mp3 = tmp_path / "voice_fail.mp3"

    def always_fail(self, text: str, output_path: str, style_prompt: str = "") -> str:
        raise RuntimeError("429 RESOURCE_EXHAUSTED")

    with patch.object(GeminiTTSProvider, "synthesize_sync", always_fail), patch(
        "backend.app.dsa.alerts.send_voice_exhausted_email",
        return_value={"email_sent": True, "provider": "brevo"},
    ) as mock_email:
        with pytest.raises(VoicePoolExhaustedError):
            GeminiTTSProvider.synthesize_with_key_pool(
                text="Test exhaustion",
                output_path=str(out_mp3),
                keys=["k1", "k2", "k3"],
                strict=True,
                problem_title="#01 Trapping Rain Water",
            )

    assert mock_email.called
    assert not out_mp3.exists()


@pytest.mark.asyncio
async def test_scheduler_halts_and_never_publishes_when_voice_pool_exhausted(tmp_path: Path):
    store = DSAStore(base_dir=tmp_path)
    scheduler = DSADailyScheduler(store=store)

    async def boom_render(*args, **kwargs):
        raise VoicePoolExhaustedError("All keys exhausted and Brevo alert sent.")

    with patch("backend.app.dsa.scheduler.render_dsa_reel", side_effect=boom_render), patch(
        "backend.app.dsa.scheduler.InstagramAgent"
    ) as mock_ig_agent:
        res = await scheduler.execute_daily_slot(slot_index=1, auto_publish=True, dry_run=False)

    assert res["status"] == "ABORTED_VOICE_EXHAUSTED"
    assert res["email_alert_triggered"] is True
    assert not mock_ig_agent.called
    st = await store.get_state(res["problem_index"])
    assert st.publish_status == "FAILED"
    assert st.video_status == "FAILED"


@pytest.mark.asyncio
async def test_comment_to_pdf_dm_automation_and_deduplication(tmp_path: Path):
    svc = DSACommentDMService(base_dir=tmp_path)
    # 1. Irrelevant comment ignored
    ignored = await svc.process_comment_event(comment_id="c_001", text="Nice video bro!", username="student1")
    assert ignored["status"] == "IGNORED_NO_KEYWORD"

    # 2. PDF comment triggers direct PDF file DM + "Sent to your DMs" comment reply
    sent = await svc.process_comment_event(comment_id="c_002", text="PDF", username="student2", dry_run=True)
    assert sent["status"] == "DRY_RUN_SENT"
    assert "/api/dsa/pdf/latest" in sent["pdf_attachment_url"]
    assert "Sent to your DMs" in sent["comment_reply"]

    # Simulate already SENT / REPLIED_IN_COMMENTS deduplication
    await svc._record_log({"comment_id": "c_sent_99", "status": "SENT"})
    dup = await svc.process_comment_event(comment_id="c_sent_99", text="send pdf please", dry_run=True)
    assert dup["status"] == "SKIPPED_DUPLICATE"

    await svc._record_log({"comment_id": "c_rep_88", "status": "REPLIED_IN_COMMENTS"})
    dup2 = await svc.process_comment_event(comment_id="c_rep_88", text="PDF", dry_run=True)
    assert dup2["status"] == "SKIPPED_DUPLICATE"


def test_cron_tick_supports_get_and_post_for_keepalive():
    from fastapi.testclient import TestClient
    from backend.app.main import app

    client = TestClient(app)
    with patch("backend.app.dsa.comment_dm.DSACommentDMService.poll_and_reply_pdf_comments", return_value={"status": "MOCK"}):
        res_get = client.get("/api/dsa/cron/tick")
        res_post = client.post("/api/dsa/cron/tick")
    assert res_get.status_code == 200
    assert res_get.json()["status"] == "TICK_OK"
    assert res_post.status_code == 200
    assert res_post.json()["status"] == "TICK_OK"


def test_zero_duplicate_questions_across_all_60_problems():
    from backend.app.dsa.validator import verify_no_duplicate_questions
    res = verify_no_duplicate_questions()
    assert res["passed"] is True
    assert res["total_unique_problems"] == 60


@pytest.mark.asyncio
async def test_scheduler_blocks_duplicate_leetcode_number(tmp_path: Path):
    store = DSAStore(base_dir=tmp_path)
    await store.upsert_state(1, {"publish_status": "PUBLISHED", "instagram_url": "https://www.instagram.com/reel/test/"})
    scheduler = DSADailyScheduler(store=store)
    res = await scheduler.execute_daily_slot(slot_index=1, auto_publish=True, dry_run=False, problem_index_override=1)
    assert res["status"] == "SKIPPED_DUPLICATE_QUESTION"
    assert res["leetcode_number"] == 42


def test_season2_topics_unique_with_h3_prompts():
    from backend.app.dsa.season2_topics import get_all_season2_topics

    topics = get_all_season2_topics()
    assert len(topics) == 20
    assert len({t.title for t in topics}) == 20
    assert len({t.topic_index for t in topics}) == 20
    assert all(len(t.h3_prompts) == 5 and len(t.shot_table) == 5 for t in topics)
