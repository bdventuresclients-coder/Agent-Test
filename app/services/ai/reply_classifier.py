"""Classify inbound email reply intent using Claude."""
import json
import anthropic
from app.config import get_settings

SYSTEM_PROMPT = """You are an expert sales email analyst. Classify the intent of the following email reply.

Return a JSON object with exactly these fields:
{
  "intent": one of: "interested" | "not_interested" | "question" | "ooo" | "unsubscribe" | "other",
  "confidence": one of: "high" | "medium" | "low",
  "summary": "1-2 sentence summary of what the person said"
}

Intent definitions:
- interested: They want to learn more, schedule a call, or are open to discussing
- not_interested: They declined, not the right fit, or not interested
- question: They have a specific question about the product/service
- ooo: Out of office auto-reply
- unsubscribe: They are asking to be removed from the list
- other: Anything else that doesn't fit the above

Return ONLY the JSON object, no other text."""


def classify_reply(body: str) -> dict:
    """Returns {intent, confidence, summary}."""
    settings = get_settings()
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=256,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Email reply:\n\n{body[:3000]}"}],
    )

    text = message.content[0].text.strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"intent": "other", "confidence": "low", "summary": text[:200]}
