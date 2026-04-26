import os
import urllib.parse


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


def build_wame_link(to_number: str, message: str, pdf_url: str | None = None) -> str:
    """Build a wa.me deep-link that opens WhatsApp with a pre-filled message.

    If pdf_url is provided it is appended so the recipient can access the PDF.
    """
    clean = to_number.lstrip("whatsapp:").strip().replace(" ", "")
    if not clean.startswith("+"):
        clean = "+" + clean
    full_message = message
    if pdf_url:
        full_message = f"{message}\n\n📎 Your personalised Scaler report:\n{pdf_url}"
    encoded = urllib.parse.quote(full_message, safe="")
    return f"https://wa.me/{clean.lstrip('+')}?text={encoded}"


_TWILIO_MAX_CHARS = 1550  # Twilio hard limit is 1600; keep 50 chars buffer


def _safe_truncate(text: str, max_chars: int = _TWILIO_MAX_CHARS) -> str:
    """Truncate message to fit within Twilio's character limit."""
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3] + "..."


def send_whatsapp_message(to_number: str, message: str) -> dict:
    """Send a WhatsApp text message via Twilio."""
    try:
        client = _get_twilio_client()
        msg = client.messages.create(
            from_=_get_twilio_from(),
            to=_normalize_to(to_number),
            body=_safe_truncate(message),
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
    Fallback 1: send cover message + URL in the body text.
    Fallback 2: return a wa.me deep-link so the BDA can share manually.
    """
    wame_link = build_wame_link(to_number, cover_message, pdf_url=public_pdf_url) if to_number else None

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
                    "wame_link": wame_link,
                }
            except Exception as attach_err:
                # Fallback 1: text message with PDF link
                fallback_body = _safe_truncate(
                    f"{cover_message}\n\n"
                    f"📎 View your personalised Scaler report:\n{public_pdf_url}"
                )
                try:
                    msg = client.messages.create(
                        from_=_get_twilio_from(),
                        to=_normalize_to(to_number),
                        body=fallback_body,
                    )
                    return {
                        "success": True,
                        "method": "twilio_link_fallback",
                        "sid": msg.sid,
                        "status": msg.status,
                        "attachment_error": str(attach_err),
                        "wame_link": wame_link,
                        "pdf_url": public_pdf_url,
                    }
                except Exception as text_err:
                    # Fallback 2: wa.me deep-link for manual sharing
                    return {
                        "success": False,
                        "method": "wame_manual_fallback",
                        "error": str(text_err),
                        "wame_link": wame_link,
                        "pdf_url": public_pdf_url,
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
                "wame_link": wame_link,
                "note": "No public URL available for PDF attachment.",
            }

    except Exception as e:
        return {
            "success": False,
            "method": "wame_manual_fallback",
            "error": str(e),
            "wame_link": wame_link,
        }


def get_public_pdf_url(filename: str) -> str | None:
    """Build the public URL for a PDF served from the Streamlit static folder.

    Prefers the stable .replit.app production domain over the ephemeral dev
    domain so that Twilio (and any external service) can reliably fetch the file.
    """
    # Prefer a deployed .replit.app domain — it's stable and externally reachable
    for candidate in os.environ.get("REPLIT_DOMAINS", "").split(","):
        candidate = candidate.strip()
        if candidate.endswith(".replit.app"):
            return f"https://{candidate}/app/static/pdfs/{filename}"

    # Fall back to the dev domain (works inside Replit's internal network)
    dev_domain = os.environ.get("REPLIT_DEV_DOMAIN", "").strip()
    if dev_domain:
        return f"https://{dev_domain}/app/static/pdfs/{filename}"

    return None
