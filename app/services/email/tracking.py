"""Inject tracking pixel and wrap links in outgoing email HTML."""
import re
import secrets
from urllib.parse import urlencode, quote
from app.config import get_settings


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def inject_tracking(html: str, open_token: str, click_tokens: dict[str, str]) -> str:
    """
    - Injects a 1x1 tracking pixel for open tracking.
    - Replaces href values with redirect URLs for click tracking.
    click_tokens: {original_url: token}
    """
    settings = get_settings()
    base = settings.base_url.rstrip("/")

    # Wrap links
    def replace_link(match: re.Match) -> str:
        original_url = match.group(1)
        # Skip unsubscribe / mailto links
        if original_url.startswith("mailto:") or "unsubscribe" in original_url:
            return match.group(0)
        token = click_tokens.get(original_url, generate_token())
        redirect = f"{base}/track/click/{token}?url={quote(original_url, safe='')}"
        return f'href="{redirect}"'

    html = re.sub(r'href="([^"]+)"', replace_link, html)

    # Append open pixel before </body>
    pixel = f'<img src="{base}/track/open/{open_token}" width="1" height="1" style="display:none" />'
    if "</body>" in html:
        html = html.replace("</body>", f"{pixel}</body>")
    else:
        html += pixel

    return html


def extract_links(html: str) -> list[str]:
    """Return all href URLs in the HTML (for pre-generating click tokens)."""
    return re.findall(r'href="([^"]+)"', html)
