"""Draft reply emails using Claude based on classified intent."""
import anthropic
from app.config import get_settings


def write_draft(
    reply_body: str,
    intent: str,
    lead_first_name: str,
    lead_company: str | None,
    campaign_from_name: str | None,
    calendly_link: str | None,
) -> str:
    """Generate a reply draft. Returns plain HTML string."""
    settings = get_settings()
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    calendly_note = ""
    if calendly_link and intent == "interested":
        calendly_note = f"\n\nInclude this Calendly booking link naturally in the email: {calendly_link}"

    system = f"""You are a sales professional writing a reply to an inbound email.
Keep replies concise (3-5 sentences max), friendly, and professional.
Sign off as {campaign_from_name or 'the team'}.
Return only the email body as plain HTML (no subject line, no full page markup, just <p> tags).{calendly_note}"""

    intent_context = {
        "interested": "They are interested and want to move forward. Book a call with them.",
        "question": "They have a question. Answer it helpfully and invite them to connect.",
        "ooo": "They are out of office. Reply briefly acknowledging this and say you'll follow up.",
        "other": "Respond appropriately based on their message.",
    }.get(intent, "Respond appropriately.")

    prompt = f"""Lead name: {lead_first_name}
Company: {lead_company or 'unknown'}
Their intent: {intent} — {intent_context}

Their original reply:
{reply_body[:2000]}

Write a reply email body now."""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text.strip()
