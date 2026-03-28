from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from pathlib import Path

from app.database import Base, engine
from app.api.v1.router import api_router, auth_router, tracking_router
from app.api.v1.auth import get_current_user

# Import all models so Alembic / SQLAlchemy can discover them
import app.models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="LeadFlow",
    description="Lead scraping + email automation + AI reply handling",
    version="1.0.0",
    lifespan=lifespan,
)

BASE_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Register routers
app.include_router(api_router)
app.include_router(auth_router)
app.include_router(tracking_router)


# ─── UI Page Routes ────────────────────────────────────────────────────────────

def _require_auth(request: Request):
    """Returns username or None if not authenticated."""
    return get_current_user(request)


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("ui/login.html", {"request": request})


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    user = _require_auth(request)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse("ui/dashboard.html", {"request": request, "user": user})


@app.get("/leads", response_class=HTMLResponse)
def leads_page(request: Request):
    user = _require_auth(request)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse("ui/leads.html", {"request": request, "user": user})


@app.get("/campaigns", response_class=HTMLResponse)
def campaigns_page(request: Request):
    user = _require_auth(request)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse("ui/campaigns.html", {"request": request, "user": user})


@app.get("/campaigns/{campaign_id}", response_class=HTMLResponse)
def campaign_detail_page(campaign_id: str, request: Request):
    user = _require_auth(request)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse(
        "ui/campaign_detail.html",
        {"request": request, "user": user, "campaign_id": campaign_id},
    )


@app.get("/email-accounts", response_class=HTMLResponse)
def email_accounts_page(request: Request):
    user = _require_auth(request)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse("ui/email_accounts.html", {"request": request, "user": user})


@app.get("/replies", response_class=HTMLResponse)
def replies_page(request: Request):
    user = _require_auth(request)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse("ui/replies.html", {"request": request, "user": user})


@app.get("/analytics", response_class=HTMLResponse)
def analytics_page(request: Request):
    user = _require_auth(request)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse("ui/analytics.html", {"request": request, "user": user})
