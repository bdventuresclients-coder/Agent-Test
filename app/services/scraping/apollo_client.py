"""Apollo.ai API client for lead search and enrichment."""
import httpx
from app.config import get_settings

APOLLO_BASE = "https://api.apollo.io/v1"


def _headers() -> dict:
    settings = get_settings()
    return {
        "Content-Type": "application/json",
        "Cache-Control": "no-cache",
        "X-Api-Key": settings.apollo_api_key,
    }


async def search_people(
    titles: list[str] = [],
    industries: list[str] = [],
    locations: list[str] = [],
    company_sizes: list[str] = [],
    keywords: list[str] = [],
    limit: int = 50,
) -> list[dict]:
    """Search for people on Apollo.ai and return raw person records."""
    payload = {
        "per_page": min(limit, 100),
        "page": 1,
    }
    if titles:
        payload["person_titles"] = titles
    if industries:
        payload["organization_industry_tag_ids"] = industries
    if locations:
        payload["person_locations"] = locations
    if company_sizes:
        payload["organization_num_employees_ranges"] = company_sizes
    if keywords:
        payload["q_keywords"] = " ".join(keywords)

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{APOLLO_BASE}/mixed_people/search",
            json=payload,
            headers=_headers(),
        )
        resp.raise_for_status()
        data = resp.json()

    people = data.get("people", [])
    return [_normalize(p) for p in people]


async def enrich_person(email: str) -> dict | None:
    """Enrich a contact by email address."""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{APOLLO_BASE}/people/match",
            json={"email": email, "reveal_personal_emails": False},
            headers=_headers(),
        )
        if resp.status_code != 200:
            return None
        data = resp.json()

    person = data.get("person")
    if not person:
        return None
    return _normalize(person)


def _normalize(p: dict) -> dict:
    """Map Apollo person record to our Lead fields."""
    org = p.get("organization") or {}
    employment = (p.get("employment_history") or [{}])[0]
    return {
        "apollo_id": p.get("id"),
        "first_name": p.get("first_name"),
        "last_name": p.get("last_name"),
        "email": p.get("email"),
        "title": p.get("title") or employment.get("title"),
        "company": p.get("organization_name") or org.get("name"),
        "linkedin_url": p.get("linkedin_url"),
        "phone": (p.get("phone_numbers") or [{}])[0].get("sanitized_number"),
        "location": p.get("city"),
        "industry": org.get("industry"),
    }
