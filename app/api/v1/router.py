from fastapi import APIRouter
from app.api.v1 import leads, campaigns, email_accounts, sequences, replies, analytics, tracking, templates, auth

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(leads.router)
api_router.include_router(campaigns.router)
api_router.include_router(email_accounts.router)
api_router.include_router(sequences.router)
api_router.include_router(replies.router)
api_router.include_router(analytics.router)
api_router.include_router(templates.router)

# Auth (no /api/v1 prefix for login/logout — used by UI)
auth_router = APIRouter()
auth_router.include_router(auth.router)

# Tracking endpoints live at root level (no /api/v1 prefix — embedded in emails)
tracking_router = APIRouter()
tracking_router.include_router(tracking.router)
