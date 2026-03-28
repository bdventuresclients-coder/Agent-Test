# LeadFlow

Lead scraping + cold email automation + AI reply handling.

- **Lead Scraping** — import leads from Apollo.ai API
- **Email Sequences** — multi-step campaigns with open/click tracking
- **Multi-Inbox** — connect 3–5 Gmail or SMTP accounts, max 40 emails/day each
- **AI Reply Handling** — Claude classifies replies and drafts responses for human review
- **Simple UI** — clean Bootstrap dashboard, no build step required

---

## Quick Start

### 1. Install dependencies
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env with your API keys and credentials
```

### 3. Start Redis (for Celery background jobs)
```bash
docker-compose up -d redis
# OR if Redis is installed locally: redis-server
```

### 4. Run the app
```bash
uvicorn app.main:app --reload
```
Open http://localhost:8000 → Login with `APP_USERNAME` / `APP_PASSWORD` from `.env`

### 5. Run background workers (email sequences + reply polling)
```bash
# In a separate terminal:
celery -A app.worker worker --beat --loglevel=info
```

---

## Workflow

1. **Connect Email Accounts** → `/email-accounts` → Connect Gmail (OAuth) or add SMTP
2. **Import Leads** → `/leads` → Import from Apollo.ai or add manually
3. **Create Campaign** → `/campaigns` → Set name, from name, Calendly link
4. **Add Sequence Steps** → Pick from built-in templates or write your own
5. **Enroll Leads** → Select leads to add to the campaign
6. **Launch** → Celery worker sends emails automatically on schedule
7. **Review Replies** → `/replies` → See AI-classified replies, edit & send drafts

---

## Configuration

| Variable | Description |
|---|---|
| `APP_USERNAME` / `APP_PASSWORD` | UI login credentials |
| `APOLLO_API_KEY` | Apollo.ai API key for lead imports |
| `ANTHROPIC_API_KEY` | Claude API key for AI reply handling |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | Gmail OAuth2 app credentials |
| `CALENDLY_LINK` | Default Calendly link injected into reply drafts |
| `ENCRYPTION_KEY` | Fernet key for encrypting stored SMTP passwords |
| `DEFAULT_DAILY_EMAIL_LIMIT` | Max emails per inbox per day (default: 40) |

---

## Email Templates

10 pre-written cold email templates available at `/api/v1/templates`:
- SaaS Pain Point Hook + Follow-up + Break-up
- Agency ROI-Focused + Follow-up
- B2B Services Problem/Solution + Social Proof
- Recruiting Passive Candidate
- Pattern Interrupt (ultra short)
- Universal Bump Follow-up

---

## API Docs

Swagger UI: http://localhost:8000/docs
