import threading

import gradio as gr
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from app.auth.routes import router
from app.config import settings
from app.llm import warm_up
from app.ui.gradio_app import BOT_AVATAR, MOBILE_JS, SESSION_SECRET, demo
from app.ui.style import CSS, THEME

PUBLIC_PATHS = ("/auth/",)
SESSION_DAYS = 30

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router)


@app.middleware("http")
async def require_login(request: Request, call_next):
    if request.session.get("username") or request.url.path.startswith(PUBLIC_PATHS):
        return await call_next(request)
    if request.method == "GET" and "text/html" in request.headers.get("accept", ""):
        return RedirectResponse("/auth/login", status_code=303)
    return JSONResponse({"error": "login required"}, status_code=401)


app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, session_cookie="carbot_auth",
                   max_age=SESSION_DAYS * 86400, same_site="lax", https_only=settings.secure_cookies)

app = gr.mount_gradio_app(app, demo.queue(default_concurrency_limit=1), path="/",
                          auth_dependency=lambda request: request.session.get("username"),
                          theme=THEME, css=CSS, js=MOBILE_JS, allowed_paths=[str(BOT_AVATAR.parent)])


if __name__ == "__main__":
    threading.Thread(target=warm_up, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=7860)
