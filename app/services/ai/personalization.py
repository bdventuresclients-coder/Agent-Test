"""Personalize email opening lines using Claude."""
import anthropic
from app.config import get_settings


def personalize_opening(
    template_html: str,
    first_name: str,
    company: str | None,
    title: str | None,
    industry: str | None,
) -> str:
    """Rewrite the first sentence/paragraph of an email to be hyper-personalized."""
    settings = get_settings()
    if not settings.anthropic_api_key:
        return template_html

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    system = """You are an expert cold email copywriter. Your job is to rewrite only the opening
line of an email to make it feel personally written for the specific recipient.
Keep the rest of the email exactly the same.
Return the full email HTML with only the opening changed.
Do not add fake compliments or fabricated research — keep it simple and genuine."""

    prompt = f"""Recipient: {first_name}, {title or ''} at {company or 'their company'} ({industry or 'unknown industry'})

Email to personalize:
{template_html[:3000]}

Return the full updated email HTML."""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text.strip()
