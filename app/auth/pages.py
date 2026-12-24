from html import escape
from pathlib import Path

LOGO = (Path(__file__).parents[1] / "ui" / "assets" / "bot.svg").read_text(encoding="utf-8")
FLAGS = {"uz": "🇺🇿", "ru": "🇷🇺", "en": "🇬🇧"}

TEXT = {
    "uz": {
        "subtitle": "O'zbekiston mashina bozori bo'yicha AI yordamchi",
        "login_title": "Hisobingizga kiring", "register_title": "Ro'yxatdan o'ting",
        "username_title": "Username tanlang",
        "username_sub": "Bu nom suhbatlarda ko'rinadi. Keyin o'zgartirib bo'lmaydi.",
        "login": "Email yoki username", "email": "Email", "username": "Username", "password": "Parol",
        "password2": "Parolni takrorlang", "submit_login": "Kirish", "submit_register": "Ro'yxatdan o'tish",
        "submit_username": "Saqlash va davom etish", "google": "Google bilan davom etish", "or": "yoki",
        "no_account": "Hisobingiz yo'qmi?", "to_register": "Ro'yxatdan o'ting",
        "have_account": "Hisobingiz bormi?", "to_login": "Kiring",
        "username_hint": "3–24 belgi: kichik lotin harflari, raqamlar va _",
        "password_hint": "Kamida 8 ta belgi",
        "errors": {
            "bad_credentials": "Login yoki parol noto'g'ri.",
            "too_many": "Urinishlar juda ko'p. 10 daqiqadan keyin qayta urinib ko'ring.",
            "email_invalid": "Email manzil noto'g'ri.",
            "email_taken": "Bu email bilan hisob allaqachon bor. Kiring.",
            "username_invalid": "Username 3–24 belgidan iborat bo'lsin: kichik lotin harflari, raqamlar va _.",
            "username_taken": "Bu username band. Boshqasini tanlang.",
            "password_short": "Parol kamida 8 ta belgidan iborat bo'lsin.",
            "password_mismatch": "Parollar bir xil emas.",
            "csrf": "Sahifa eskirib qoldi. Qayta urinib ko'ring.",
            "google_failed": "Google orqali kirib bo'lmadi. Qayta urinib ko'ring.",
            "db_down": "Ma'lumotlar bazasi ishlamayapti. Keyinroq urinib ko'ring.",
        },
    },
    "ru": {
        "subtitle": "AI-помощник по авторынку Узбекистана",
        "login_title": "Войдите в аккаунт", "register_title": "Регистрация",
        "username_title": "Выберите имя пользователя",
        "username_sub": "Это имя будет видно в чате. Изменить его потом нельзя.",
        "login": "Email или имя пользователя", "email": "Email", "username": "Имя пользователя",
        "password": "Пароль", "password2": "Повторите пароль", "submit_login": "Войти",
        "submit_register": "Зарегистрироваться", "submit_username": "Сохранить и продолжить",
        "google": "Продолжить с Google", "or": "или", "no_account": "Нет аккаунта?",
        "to_register": "Зарегистрируйтесь", "have_account": "Уже есть аккаунт?", "to_login": "Войдите",
        "username_hint": "3–24 символа: строчные латинские буквы, цифры и _",
        "password_hint": "Минимум 8 символов",
        "errors": {
            "bad_credentials": "Неверный логин или пароль.",
            "too_many": "Слишком много попыток. Попробуйте через 10 минут.",
            "email_invalid": "Неверный email.",
            "email_taken": "Аккаунт с этим email уже есть. Войдите.",
            "username_invalid": "Имя: 3–24 символа, строчные латинские буквы, цифры и _.",
            "username_taken": "Это имя занято. Выберите другое.",
            "password_short": "Пароль должен быть не короче 8 символов.",
            "password_mismatch": "Пароли не совпадают.",
            "csrf": "Страница устарела. Попробуйте ещё раз.",
            "google_failed": "Не удалось войти через Google. Попробуйте ещё раз.",
            "db_down": "База данных недоступна. Попробуйте позже.",
        },
    },
    "en": {
        "subtitle": "AI assistant for Uzbekistan's car market",
        "login_title": "Sign in to your account", "register_title": "Create an account",
        "username_title": "Choose a username",
        "username_sub": "This name is shown in the chat. It can't be changed later.",
        "login": "Email or username", "email": "Email", "username": "Username", "password": "Password",
        "password2": "Repeat password", "submit_login": "Sign in", "submit_register": "Create account",
        "submit_username": "Save and continue", "google": "Continue with Google", "or": "or",
        "no_account": "No account yet?", "to_register": "Sign up", "have_account": "Already have an account?",
        "to_login": "Sign in", "username_hint": "3–24 characters: lowercase letters, digits and _",
        "password_hint": "At least 8 characters",
        "errors": {
            "bad_credentials": "Wrong login or password.",
            "too_many": "Too many attempts. Try again in 10 minutes.",
            "email_invalid": "Invalid email address.",
            "email_taken": "An account with this email already exists. Sign in.",
            "username_invalid": "Username: 3–24 lowercase letters, digits and _.",
            "username_taken": "This username is taken. Pick another one.",
            "password_short": "Password must be at least 8 characters.",
            "password_mismatch": "Passwords don't match.",
            "csrf": "The page expired. Please try again.",
            "google_failed": "Google sign-in failed. Please try again.",
            "db_down": "The database is unavailable. Try again later.",
        },
    },
}

GOOGLE_ICON = ('<svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">'
               '<path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12'
               ' 12-12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3'
               '-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3l5.7'
               '-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2'
               '-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2"'
               ' d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/>'
               '</svg>')

CSS = """
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px 16px;
font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#0f172a;
background:radial-gradient(1200px 600px at 50% -10%,#ede9fe 0,#f5f7fb 60%)}
.card{width:100%;max-width:400px;background:#fff;border:1px solid #e6e9f0;border-radius:20px;padding:32px 28px;
box-shadow:0 10px 30px rgba(76,29,149,.08)}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:22px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:1.15rem}
.brand svg{width:34px;height:34px}
.langs{display:flex;gap:2px;background:#f1f5f9;border-radius:10px;padding:3px}
.langs a{width:34px;height:28px;display:flex;align-items:center;justify-content:center;border-radius:8px;
text-decoration:none;filter:grayscale(.6);opacity:.6}
.langs a.on{background:#fff;filter:none;opacity:1;box-shadow:inset 0 0 0 1.5px #7c3aed}
h1{font-size:1.4rem;margin:0 0 6px;letter-spacing:-.01em}
.sub{color:#64748b;font-size:.92rem;margin:0 0 22px;line-height:1.45}
label{display:block;font-size:.85rem;font-weight:600;margin:14px 0 6px}
input{width:100%;height:44px;border:1px solid #d9dee8;border-radius:12px;padding:0 14px;font:inherit;font-size:.95rem;
background:#fff;transition:border-color .15s,box-shadow .15s}
input:focus{outline:none;border-color:#7c3aed;box-shadow:0 0 0 4px rgba(124,58,237,.15)}
.hint{color:#94a3b8;font-size:.78rem;margin-top:5px}
.btn{width:100%;height:46px;border:0;border-radius:12px;font:inherit;font-weight:600;font-size:.95rem;cursor:pointer;
display:flex;align-items:center;justify-content:center;gap:10px;text-decoration:none}
.primary{margin-top:22px;background:#7c3aed;color:#fff}
.primary:hover{background:#6d28d9}
.google{background:#fff;color:#0f172a;border:1px solid #d9dee8}
.google:hover{background:#f8fafc}
.or{display:flex;align-items:center;gap:12px;color:#94a3b8;font-size:.8rem;margin:18px 0 4px}
.or:before,.or:after{content:"";flex:1;height:1px;background:#e6e9f0}
.error{background:#fef2f2;color:#b91c1c;border:1px solid #fecaca;border-radius:12px;padding:10px 12px;
font-size:.88rem;margin-bottom:6px}
.foot{text-align:center;color:#64748b;font-size:.9rem;margin-top:22px}
.foot a{color:#7c3aed;font-weight:600;text-decoration:none}
@media (prefers-color-scheme:dark){
body{color:#e2e8f0;background:radial-gradient(1200px 600px at 50% -10%,#2e1065 0,#0b1020 60%)}
.card{background:#111827;border-color:#1f2937;box-shadow:none}
.langs{background:#1f2937}.langs a.on{background:#111827}
input{background:#0b1020;border-color:#334155;color:#e2e8f0}
.google{background:#0b1020;color:#e2e8f0;border-color:#334155}.google:hover{background:#1f2937}
.or:before,.or:after{background:#1f2937}
.error{background:#450a0a;color:#fecaca;border-color:#7f1d1d}}
"""


def field(name: str, label: str, kind: str = "text", value: str = "", hint: str = "", auto: str = "") -> str:
    hint_html = f'<div class="hint">{escape(hint)}</div>' if hint else ""
    return (f'<label for="{name}">{escape(label)}</label><input id="{name}" name="{name}" type="{kind}" '
            f'value="{escape(value)}" autocomplete="{auto}" required>{hint_html}')


def render(page: str, lang: str, csrf: str, error: str | None = None, values: dict | None = None,
           google: bool = False) -> str:
    t, values = TEXT[lang], values or {}
    langs = "".join(f'<a href="?lang={code}" class="{"on" if code == lang else ""}" aria-label="{code}">{flag}</a>'
                    for code, flag in FLAGS.items())
    error_html = f'<div class="error" role="alert">{escape(t["errors"].get(error, error))}</div>' if error else ""
    google_html = (f'<a class="btn google" href="/auth/google">{GOOGLE_ICON}{escape(t["google"])}</a>'
                   f'<div class="or">{escape(t["or"])}</div>') if google and page != "username" else ""
    if page == "login":
        title, sub = t["login_title"], t["subtitle"]
        fields = (field("login", t["login"], value=values.get("login", ""), auto="username")
                  + field("password", t["password"], "password", auto="current-password"))
        button, foot = t["submit_login"], f'{t["no_account"]} <a href="/auth/register">{t["to_register"]}</a>'
    elif page == "register":
        title, sub = t["register_title"], t["subtitle"]
        fields = (field("email", t["email"], "email", values.get("email", ""), auto="email")
                  + field("username", t["username"], value=values.get("username", ""), hint=t["username_hint"],
                          auto="username")
                  + field("password", t["password"], "password", hint=t["password_hint"], auto="new-password")
                  + field("password2", t["password2"], "password", auto="new-password"))
        button, foot = t["submit_register"], f'{t["have_account"]} <a href="/auth/login">{t["to_login"]}</a>'
    else:
        title, sub = t["username_title"], t["username_sub"]
        fields = field("username", t["username"], value=values.get("username", ""), hint=t["username_hint"],
                       auto="username")
        button, foot = t["submit_username"], ""
    foot_html = f'<div class="foot">{foot}</div>' if foot else ""
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>CarBot · {escape(title)}</title>
<style>{CSS}</style></head><body><main class="card">
<div class="top"><div class="brand">{LOGO}<span>CarBot</span></div><nav class="langs">{langs}</nav></div>
<h1>{escape(title)}</h1><p class="sub">{escape(sub)}</p>{error_html}{google_html}
<form method="post"><input type="hidden" name="csrf" value="{escape(csrf)}">{fields}
<button class="btn primary" type="submit">{escape(button)}</button></form>{foot_html}</main></body></html>"""
