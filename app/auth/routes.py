import hmac
import secrets
import time
from collections import defaultdict, deque
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from psycopg import OperationalError
from psycopg_pool import PoolTimeout

from app.auth import users
from app.auth.pages import TEXT, render
from app.config import settings

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
MAX_FAILURES = 5
FAILURE_WINDOW = 600
DB_ERRORS = (OperationalError, PoolTimeout)

router = APIRouter(prefix="/auth")
_failures: dict[str, deque] = defaultdict(deque)


def google_enabled() -> bool:
    return bool(settings.google_client_id and settings.google_client_secret)


def page_lang(request: Request) -> str:
    lang = request.query_params.get("lang") or request.session.get("lang") or "uz"
    lang = lang if lang in TEXT else "uz"
    request.session["lang"] = lang
    return lang


def csrf_token(request: Request) -> str:
    if "csrf" not in request.session:
        request.session["csrf"] = secrets.token_urlsafe(24)
    return request.session["csrf"]


def valid_csrf(request: Request, form) -> bool:
    expected = request.session.get("csrf", "")
    return bool(expected) and hmac.compare_digest(expected, str(form.get("csrf", "")))


def show(request: Request, page: str, error: str | None = None, values: dict | None = None, status: int = 200):
    html = render(page, page_lang(request), csrf_token(request), error, values, google_enabled())
    return HTMLResponse(html, status_code=status)


def sign_in(request: Request, user: dict) -> RedirectResponse:
    lang = request.session.get("lang", "uz")
    request.session.clear()
    request.session.update(user_id=user["id"], username=user["username"], lang=lang)
    return RedirectResponse("/", status_code=303)


def too_many(key: str) -> bool:
    attempts, now = _failures[key], time.monotonic()
    while attempts and now - attempts[0] > FAILURE_WINDOW:
        attempts.popleft()
    return len(attempts) >= MAX_FAILURES


def client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.get("/login")
def login_page(request: Request):
    if request.session.get("username"):
        return RedirectResponse("/", status_code=303)
    return show(request, "login")


@router.post("/login")
async def login(request: Request):
    form = await request.form()
    values = {"login": str(form.get("login", ""))}
    if not valid_csrf(request, form):
        return show(request, "login", "csrf", values, 400)
    key = client_key(request)
    if too_many(key):
        return show(request, "login", "too_many", values, 429)
    try:
        user = users.authenticate(values["login"], str(form.get("password", "")))
    except DB_ERRORS:
        return show(request, "login", "db_down", values, 503)
    if not user:
        _failures[key].append(time.monotonic())
        return show(request, "login", "bad_credentials", values, 401)
    _failures.pop(key, None)
    return sign_in(request, user)


@router.get("/register")
def register_page(request: Request):
    if request.session.get("username"):
        return RedirectResponse("/", status_code=303)
    return show(request, "register")


@router.post("/register")
async def register(request: Request):
    form = await request.form()
    values = {"email": str(form.get("email", "")), "username": str(form.get("username", ""))}
    if not valid_csrf(request, form):
        return show(request, "register", "csrf", values, 400)
    try:
        user, error = users.create_user(values["email"], values["username"], str(form.get("password", "")),
                                        str(form.get("password2", "")))
    except DB_ERRORS:
        return show(request, "register", "db_down", values, 503)
    if error:
        return show(request, "register", error, values, 400)
    return sign_in(request, user)


def google_redirect_uri(request: Request) -> str:
    return settings.google_redirect_uri or str(request.url_for("google_callback"))


@router.get("/google")
def google_start(request: Request):
    if not google_enabled():
        return RedirectResponse("/auth/login", status_code=303)
    state = secrets.token_urlsafe(24)
    request.session["oauth_state"] = state
    query = urlencode({"client_id": settings.google_client_id, "redirect_uri": google_redirect_uri(request),
                       "response_type": "code", "scope": "openid email profile", "state": state,
                       "prompt": "select_account"})
    return RedirectResponse(f"{GOOGLE_AUTH_URL}?{query}", status_code=303)


@router.get("/google/callback", name="google_callback")
def google_callback(request: Request, code: str = "", state: str = ""):
    expected = request.session.pop("oauth_state", "")
    if not (google_enabled() and code and expected and hmac.compare_digest(expected, state)):
        return show(request, "login", "google_failed", status=400)
    try:
        with httpx.Client(timeout=10, headers={"User-Agent": "CarBot/0.1 (open-source car market assistant)"}) as client:
            token = client.post(GOOGLE_TOKEN_URL, data={
                "code": code, "client_id": settings.google_client_id, "client_secret": settings.google_client_secret,
                "redirect_uri": google_redirect_uri(request), "grant_type": "authorization_code"}).raise_for_status()
            info = client.get(GOOGLE_USERINFO_URL, headers={
                "Authorization": f"Bearer {token.json()['access_token']}"}).raise_for_status().json()
    except (httpx.HTTPError, KeyError, ValueError):
        return show(request, "login", "google_failed", status=400)
    if not (info.get("sub") and info.get("email") and info.get("email_verified")):
        return show(request, "login", "google_failed", status=400)
    try:
        user = users.google_user(info["sub"], info["email"])
    except DB_ERRORS:
        return show(request, "login", "db_down", status=503)
    if user["username"]:
        return sign_in(request, user)
    request.session["pending_user"] = user["id"]
    request.session["pending_name"] = users.suggest_username(info["email"])
    return RedirectResponse("/auth/username", status_code=303)


@router.get("/username")
def username_page(request: Request):
    if not request.session.get("pending_user"):
        return RedirectResponse("/auth/login", status_code=303)
    return show(request, "username", values={"username": request.session.get("pending_name", "")})


@router.post("/username")
async def choose_username(request: Request):
    form = await request.form()
    user_id, values = request.session.get("pending_user"), {"username": str(form.get("username", ""))}
    if not user_id:
        return RedirectResponse("/auth/login", status_code=303)
    if not valid_csrf(request, form):
        return show(request, "username", "csrf", values, 400)
    try:
        user, error = users.set_username(user_id, values["username"])
    except DB_ERRORS:
        return show(request, "username", "db_down", values, 503)
    if error:
        return show(request, "username", error, values, 400)
    return sign_in(request, user)


@router.get("/logout")
def logout(request: Request):
    if request.headers.get("sec-fetch-site", "same-origin") in ("same-origin", "none"):
        lang = request.session.get("lang", "uz")
        request.session.clear()
        request.session["lang"] = lang
    return RedirectResponse("/auth/login", status_code=303)
