import os
import requests
from pathlib import Path


def _get_twilio_client():
    from twilio.rest import Client
    sid = os.environ.get("TWILIO_ACCOUNT_SID")
    token = os.environ.get("TWILIO_AUTH_TOKEN")
    if not sid or not token:
        raise ValueError(
            "Twilio credentials not configured. "
            "Please set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in Secrets."
        )
    return Client(sid, token)


def _get_twilio_from():
    from_number = os.environ.get("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
    if not from_number.startswith("whatsapp:"):
        from_number = f"whatsapp:{from_number}"
    return from_number


def _normalize_to(number: str) -> str:
    if not number.startswith("whatsapp:"):
        number = f"whatsapp:{number}"
    return number


def send_whatsapp_message(to_number: str, message: str) -> dict:
    """Send a WhatsApp text message via Twilio."""
    try:
        client = _get_twilio_client()
        msg = client.messages.create(
            from_=_get_twilio_from(),
            to=_normalize_to(to_number),
            body=message,
        )
        return {"success": True, "sid": msg.sid, "status": msg.status}
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_whatsapp_pdf(
    to_number: str,
    cover_message: str,
    pdf_bytes: bytes,
    filename: str,
    public_pdf_url: str | None = None,
) -> dict:
    """
    Send a PDF via Twilio WhatsApp.
    Primary: attach via media_url (requires public HTTPS URL).
    Fallback: send wa.me link in message body.
    """
    try:
        client = _get_twilio_client()

        if public_pdf_url:
            try:
                msg = client.messages.create(
                    from_=_get_twilio_from(),
                    to=_normalize_to(to_number),
                    body=cover_message,
                    media_url=[public_pdf_url],
                )
                return {
                    "success": True,
                    "method": "twilio_attachment",
                    "sid": msg.sid,
                    "status": msg.status,
                }
            except Exception as attach_err:
                fallback_msg = (
                    f"{cover_message}\n\n"
                    f"📎 Your personalised Scaler report: {public_pdf_url}"
                )
                msg = client.messages.create(
                    from_=_get_twilio_from(),
                    to=_normalize_to(to_number),
                    body=fallback_msg,
                )
                return {
                    "success": True,
                    "method": "twilio_link_fallback",
                    "sid": msg.sid,
                    "status": msg.status,
                    "attachment_error": str(attach_err),
                }
        else:
            msg = client.messages.create(
                from_=_get_twilio_from(),
                to=_normalize_to(to_number),
                body=cover_message,
            )
            return {
                "success": True,
                "method": "message_only",
                "sid": msg.sid,
                "status": msg.status,
                "note": "No public URL available for PDF attachment.",
            }

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_public_pdf_url(filename: str) -> str | None:
    """Build the public URL for a PDF served from the Streamlit static folder."""
    domain = os.environ.get("REPLIT_DEV_DOMAIN") or os.environ.get("REPLIT_DOMAINS", "").split(",")[0].strip()
    if not domain:
        return None
    return f"https://{domain}/app/static/pdfs/{filename}"
