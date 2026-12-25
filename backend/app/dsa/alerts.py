"""Fail-safe alerting and error definitions for the Top-Company DSA Automation Pipeline.

Uses Brevo Transactional Email REST API (HTTPS port 443, Render cloud-friendly) as the
primary alert mechanism when all Voice API keys exhaust, with optional SMTP fallback.
"""

import json
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Any, Dict, List

import httpx

from backend.app.config import settings
from backend.app.core.logging import logger


class VoicePoolExhaustedError(RuntimeError):
    """Raised when every configured Gemini Voice API key fails or hits quota.

    Automated video generation and Instagram publishing must halt immediately
    when this exception is raised so broken/silent/unwanted reels are never posted.
    """


def _record_alert_log(payload: Dict[str, Any]) -> None:
    try:
        log_dir = Path("dsa_series") / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / "voice_pool_alerts.jsonl"
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.warning(f"[DSAAlerts] Failed to append local alert log: {exc}")


def send_voice_exhausted_email(
    problem_title: str,
    error_details: List[str],
    attempted_keys_count: int,
) -> Dict[str, Any]:
    """Send an urgent alert email via Brevo API (or SMTP fallback) when all Voice keys fail."""
    timestamp = datetime.now(timezone.utc).isoformat()
    recipient = (settings.alert_email_to or settings.brevo_sender_email or settings.smtp_user or "").strip()
    brevo_key = (getattr(settings, "brevo_api_key", "") or "").strip()
    brevo_sender = (getattr(settings, "brevo_sender_email", "") or settings.smtp_user or "").strip()
    brevo_name = (getattr(settings, "brevo_sender_name", "Python DSA Autopilot") or "Python DSA Autopilot").strip()

    smtp_host = (settings.smtp_host or "").strip()
    smtp_user = (settings.smtp_user or "").strip()
    smtp_password = (settings.smtp_password or "").strip()
    smtp_port = int(getattr(settings, "smtp_port", 587) or 587)

    safe_errors = error_details[:10]
    subject = f"[ACTION REQUIRED] DSA Reel Automation Paused - All Voice API Keys Failed ({problem_title})"
    plain_body = (
        "Hello,\n\n"
        f"Your Top-Company DSA Reel automation halted safely for: {problem_title}\n"
        f"Attempted Voice API keys: {attempted_keys_count}\n"
        f"Time (UTC): {timestamp}\n\n"
        "Result: Video generation and Instagram posting were NOT executed (as requested).\n\n"
        "Failure summary:\n"
        + "\n".join(f"- {item}" for item in safe_errors)
        + "\n\nPlease update or add fresh Google AI Studio keys to GEMINI_API_KEYS.\n"
    )
    html_body = (
        f"<h3>DSA Reel Automation Paused Safely</h3>"
        f"<p><strong>Problem:</strong> {problem_title}<br>"
        f"<strong>Attempted Voice API Keys:</strong> {attempted_keys_count}<br>"
        f"<strong>Time (UTC):</strong> {timestamp}</p>"
        f"<p>Video generation and Instagram posting were <strong>aborted</strong> cleanly.</p>"
        f"<ul>{''.join(f'<li>{item}</li>' for item in safe_errors)}</ul>"
        f"<p>Please update <code>GEMINI_API_KEYS</code> in your Render / environment config.</p>"
    )

    alert_record: Dict[str, Any] = {
        "timestamp": timestamp,
        "event": "VOICE_API_POOL_EXHAUSTED",
        "problem_title": problem_title,
        "attempted_keys_count": attempted_keys_count,
        "errors": safe_errors,
        "brevo_configured": bool(brevo_key and brevo_sender and recipient),
        "smtp_configured": bool(smtp_host and smtp_user and smtp_password and recipient),
    }

    # 1. Primary Cloud Alert: Brevo Transactional Email REST API (HTTPS 443)
    if alert_record["brevo_configured"]:
        try:
            resp = httpx.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={
                    "accept": "application/json",
                    "api-key": brevo_key,
                    "content-type": "application/json",
                },
                json={
                    "sender": {"name": brevo_name, "email": brevo_sender},
                    "to": [{"email": recipient}],
                    "subject": subject,
                    "htmlContent": html_body,
                    "textContent": plain_body,
                },
                timeout=20.0,
            )
            if resp.status_code in (200, 201, 202):
                logger.warning(f"[DSAAlerts] Brevo alert email sent to {recipient}")
                alert_record["email_sent"] = True
                alert_record["provider"] = "brevo"
                alert_record["response"] = resp.json()
                _record_alert_log(alert_record)
                return alert_record
            logger.error(f"[DSAAlerts] Brevo API returned {resp.status_code}: {resp.text[:250]}")
            alert_record["brevo_error"] = f"HTTP {resp.status_code}: {resp.text[:200]}"
        except Exception as exc:
            logger.error(f"[DSAAlerts] Brevo HTTP request failed: {exc}")
            alert_record["brevo_error"] = str(exc)

    # 2. Optional SMTP fallback
    if alert_record["smtp_configured"]:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = smtp_user
        msg["To"] = recipient
        msg.set_content(plain_body)
        try:
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=20) as server:
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
                    server.ehlo()
                    server.starttls()
                    server.ehlo()
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
            logger.warning(f"[DSAAlerts] SMTP fallback alert email sent to {recipient}")
            alert_record["email_sent"] = True
            alert_record["provider"] = "smtp"
            _record_alert_log(alert_record)
            return alert_record
        except Exception as exc:
            logger.error(f"[DSAAlerts] SMTP fallback failed: {exc}")
            alert_record["email_sent"] = False
            alert_record["reason"] = str(exc)
            _record_alert_log(alert_record)
            return alert_record

    logger.error(
        "[DSAAlerts] ALL Voice API keys failed (%d tried) for '%s'. Halted safely. "
        "Set BREVO_API_KEY, BREVO_SENDER_EMAIL, and ALERT_EMAIL_TO to receive alerts.",
        attempted_keys_count,
        problem_title,
    )
    alert_record["email_sent"] = False
    alert_record["reason"] = alert_record.get("brevo_error") or "Brevo credentials not configured (set BREVO_API_KEY, BREVO_SENDER_EMAIL, ALERT_EMAIL_TO)"
    _record_alert_log(alert_record)
    return alert_record


def _send_generic_email(subject: str, html_body: str, plain_body: str, event_name: str, extra: Dict[str, Any]) -> Dict[str, Any]:
    """Send a status email via Brevo REST API (primary) with optional SMTP fallback."""
    timestamp = datetime.now(timezone.utc).isoformat()
    recipient = (settings.alert_email_to or settings.brevo_sender_email or settings.smtp_user or "").strip()
    brevo_key = (getattr(settings, "brevo_api_key", "") or "").strip()
    brevo_sender = (getattr(settings, "brevo_sender_email", "") or settings.smtp_user or "").strip()
    brevo_name = (getattr(settings, "brevo_sender_name", "Python DSA Autopilot") or "Python DSA Autopilot").strip()
    smtp_host = (settings.smtp_host or "").strip()
    smtp_user = (settings.smtp_user or "").strip()
    smtp_password = (settings.smtp_password or "").strip()
    smtp_port = int(getattr(settings, "smtp_port", 587) or 587)

    record: Dict[str, Any] = {
        "timestamp": timestamp,
        "event": event_name,
        **extra,
        "brevo_configured": bool(brevo_key and brevo_sender and recipient),
        "smtp_configured": bool(smtp_host and smtp_user and smtp_password and recipient),
    }

    if record["brevo_configured"]:
        try:
            resp = httpx.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={"accept": "application/json", "api-key": brevo_key, "content-type": "application/json"},
                json={
                    "sender": {"name": brevo_name, "email": brevo_sender},
                    "to": [{"email": recipient}],
                    "subject": subject,
                    "htmlContent": html_body,
                    "textContent": plain_body,
                },
                timeout=20.0,
            )
            if resp.status_code in (200, 201, 202):
                logger.info(f"[DSAAlerts] {event_name} email sent via Brevo to {recipient}")
                record["email_sent"] = True
                record["provider"] = "brevo"
                _record_alert_log(record)
                return record
            record["brevo_error"] = f"HTTP {resp.status_code}: {resp.text[:200]}"
        except Exception as exc:
            record["brevo_error"] = str(exc)

    if record["smtp_configured"]:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = smtp_user
        msg["To"] = recipient
        msg.set_content(plain_body)
        try:
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=20) as server:
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
                    server.ehlo(); server.starttls(); server.ehlo()
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
            record["email_sent"] = True
            record["provider"] = "smtp"
            _record_alert_log(record)
            return record
        except Exception as exc:
            record["reason"] = str(exc)

    record["email_sent"] = False
    _record_alert_log(record)
    return record


def send_failure_retry_alert(
    problem_index: int,
    problem_title: str,
    reason: str,
    attempt: int,
    max_attempts: int,
) -> Dict[str, Any]:
    """Notify owner when a Reel fails QC/render/sync and whether regeneration is starting."""
    retrying = attempt < max_attempts
    action_text = (
        f"Automatically regenerating the video (Attempt {attempt + 1}/{max_attempts})..."
        if retrying
        else "All regeneration attempts failed. Video was NOT posted to Instagram."
    )
    subject = (
        f"[RETRYING] DSA Reel #{problem_index:02d} Failed ({problem_title}) - Regenerating"
        if retrying
        else f"[FAILED] DSA Reel #{problem_index:02d} Halted ({problem_title}) - Not Posted"
    )
    plain = (
        f"DSA Reel #{problem_index:02d}: {problem_title}\n"
        f"Attempt: {attempt}/{max_attempts}\n"
        f"Failure Reason: {reason}\n\n"
        f"Next Action: {action_text}\n"
    )
    html = (
        f"<h3>DSA Reel #{problem_index:02d} — {'Regenerating' if retrying else 'Failed & Halted'}</h3>"
        f"<p><strong>Problem:</strong> {problem_title}<br>"
        f"<strong>Attempt:</strong> {attempt}/{max_attempts}<br>"
        f"<strong>Reason:</strong> <code>{reason}</code></p>"
        f"<p>{action_text}</p>"
    )
    return _send_generic_email(
        subject=subject,
        html_body=html,
        plain_body=plain,
        event_name="REEL_FAILED_RETRY" if retrying else "REEL_FAILED_FINAL",
        extra={"problem_index": problem_index, "problem_title": problem_title, "reason": reason, "attempt": attempt},
    )


def send_publish_success_alert(
    problem_index: int,
    problem_title: str,
    instagram_url: str,
    duration_sec: float,
    qc_score: float,
    tts_source: str,
) -> Dict[str, Any]:
    """Notify owner via email as soon as a verified Reel is live on Instagram."""
    subject = f"[POSTED] DSA Reel #{problem_index:02d} Live on Instagram ({problem_title})"
    plain = (
        f"Your Top-Company DSA Reel was verified (3x Pre + 3x Post) and posted successfully!\n\n"
        f"Problem: #{problem_index:02d} {problem_title}\n"
        f"Reel URL: {instagram_url}\n"
        f"Duration: {duration_sec:.1f}s\n"
        f"QC Score: {qc_score:.1f}/100\n"
        f"Voice Source: {tts_source}\n"
    )
    html = (
        f"<h3>DSA Reel #{problem_index:02d} Posted Successfully!</h3>"
        f"<p><strong>Problem:</strong> {problem_title}<br>"
        f"<strong>Reel URL:</strong> <a href='{instagram_url}'>{instagram_url}</a><br>"
        f"<strong>Duration:</strong> {duration_sec:.1f}s<br>"
        f"<strong>QC Score:</strong> {qc_score:.1f}/100<br>"
        f"<strong>Voice Source:</strong> {tts_source}</p>"
        f"<p>Checks passed: <strong>3× Pre-Render</strong> &amp; <strong>3× Post-Render</strong>.</p>"
    )
    return _send_generic_email(
        subject=subject,
        html_body=html,
        plain_body=plain,
        event_name="REEL_PUBLISHED_SUCCESS",
        extra={"problem_index": problem_index, "problem_title": problem_title, "instagram_url": instagram_url},
    )
