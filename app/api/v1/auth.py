"""Simple username/password login returning a JWT cookie."""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Response, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from jose import jwt
from app.config import get_settings

router = APIRouter(tags=["Auth"])

TOKEN_EXPIRE_HOURS = 24
COOKIE_NAME = "leadflow_token"


def create_token(username: str) -> str:
    settings = get_settings()
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def verify_token(token: str) -> str | None:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        return payload.get("sub")
    except Exception:
        return None


def get_current_user(request: Request) -> str | None:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    return verify_token(token)


@router.post("/login")
def login(
    response: Response,
    username: str = Form(...),
    password: str = Form(...),
):
    settings = get_settings()
    if username != settings.app_username or password != settings.app_password:
        raise HTTPException(401, "Invalid credentials.")
    token = create_token(username)
    resp = RedirectResponse("/", status_code=302)
    resp.set_cookie(
        COOKIE_NAME,
        token,
        httponly=True,
        max_age=TOKEN_EXPIRE_HOURS * 3600,
        samesite="lax",
    )
    return resp


@router.post("/logout")
def logout():
    resp = RedirectResponse("/login", status_code=302)
    resp.delete_cookie(COOKIE_NAME)
    return resp
