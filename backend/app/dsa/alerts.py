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
