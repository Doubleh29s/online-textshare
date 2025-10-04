from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import json, os, time, pathlib
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# ===== 配置 =====
BASE_PATH = "/notes"    # 修改这里即可更改主路径
BASE_DIR = pathlib.Path(__file__).parent.resolve()
SECRET_KEY = os.getenv("SECRET_KEY")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, max_age=600, path=BASE_PATH)  # Cookie scoped to BASE_PATH
DATA_FILE = BASE_DIR / "data.json"
MAX_LOGIN_ATTEMPTS = 3
LOCKOUT_DURATION = 300  # 5 minutes

# 初始化数据文件
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"password": "admin", "notes": {}}, f, ensure_ascii=False, indent=2)

def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ===== 模板与静态文件 =====
app.mount(f"{BASE_PATH}/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

def require_login(request: Request):
    return request.session.get("logged_in", False)

# ===== 路由 =====

@app.get(f"{BASE_PATH}/", response_class=HTMLResponse, name="login_page")
async def login_page(request: Request):
    if require_login(request):
        return RedirectResponse(request.url_for("dashboard"), status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "error": None})

@app.post(f"{BASE_PATH}/", response_class=HTMLResponse, name="login")
async def login(request: Request, password: str = Form(...)):
    # Check for lockout
    lockout_until = request.session.get("lockout_until", 0)
    if time.time() < lockout_until:
        remaining = round(lockout_until - time.time())
        return templates.TemplateResponse("login.html", {"request": request, "error": f"登录已被锁定，请在 {remaining} 秒后重试。"})

    data = load_data()
    if password == data["password"]:
        # On successful login, clear attempts and lockout
        request.session["logged_in"] = True
        request.session.pop("login_attempts", None)
        request.session.pop("lockout_until", None)
        return RedirectResponse(request.url_for("dashboard"), status_code=302)
    else:
        # On failed login, increment attempts
        attempts = request.session.get("login_attempts", 0) + 1
        request.session["login_attempts"] = attempts

        if attempts >= MAX_LOGIN_ATTEMPTS:
            request.session["lockout_until"] = time.time() + LOCKOUT_DURATION
            request.session.pop("login_attempts", None)  # Clear attempts after lockout
            return templates.TemplateResponse("login.html", {"request": request, "error": f"密码错误次数过多，登录已锁定 {LOCKOUT_DURATION // 60} 分钟。"})
        else:
            remaining_attempts = MAX_LOGIN_ATTEMPTS - attempts
            return templates.TemplateResponse("login.html", {"request": request, "error": f"❌ 密码错误，您还有 {remaining_attempts} 次尝试机会。"})

@app.get(f"{BASE_PATH}/logout", name="logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(request.url_for("login_page"), status_code=302)

@app.get(f"{BASE_PATH}/dashboard", response_class=HTMLResponse, name="dashboard")
async def dashboard(request: Request):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    data = load_data()
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "notes": data.get("notes", {})
    })

@app.get(f"{BASE_PATH}/create_note", response_class=HTMLResponse, name="create_note_page")
async def create_note_page(request: Request):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    return templates.TemplateResponse("create_note.html", {"request": request, "error": None})

@app.post(f"{BASE_PATH}/create_note", response_class=HTMLResponse, name="create_note")
async def create_note(request: Request, title: str = Form(...)):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    
    data = load_data()
    if title in data["notes"]:
        return templates.TemplateResponse("create_note.html", {
            "request": request,
            "error": f"❌ 标题为 '{title}' 的文本已存在，请使用其他标题。"
        })
    
    data["notes"][title] = ""  # Create empty note
    save_data(data)
    return RedirectResponse(request.url_for("edit_note", title=title), status_code=302)

@app.get(f"{BASE_PATH}/note/{{title}}", response_class=HTMLResponse, name="edit_note")
async def edit_note(request: Request, title: str):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    data = load_data()
    # Redirect if note doesn't exist, to prevent arbitrary URL access
    if title not in data["notes"]:
        return RedirectResponse(request.url_for("dashboard"), status_code=302)
        
    return templates.TemplateResponse("note.html", {
        "request": request,
        "title": title,
        "content": data["notes"].get(title, "")
    })

@app.post(f"{BASE_PATH}/note/{{title}}", response_class=HTMLResponse, name="save_note")
async def save_note(request: Request, title: str, content: str = Form(...)):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    data = load_data()
    data["notes"][title] = content
    save_data(data)
    return RedirectResponse(request.url_for("dashboard"), status_code=302)

@app.get(f"{BASE_PATH}/delete/{{title}}", name="delete_note")
async def delete_note(request: Request, title: str):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    data = load_data()
    data["notes"].pop(title, None)
    save_data(data)
    return RedirectResponse(request.url_for("dashboard"), status_code=302)

@app.get(f"{BASE_PATH}/change_password", response_class=HTMLResponse, name="change_password_page")
async def change_password_page(request: Request):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    return templates.TemplateResponse("change_password.html", {"request": request, "error_msg": None, "success_msg": None})

@app.post(f"{BASE_PATH}/change_password", response_class=HTMLResponse, name="change_password")
async def change_password(request: Request, current_password: str = Form(...), new_password: str = Form(...)):
    if not require_login(request):
        return RedirectResponse(request.url_for("login_page"), status_code=302)
    
    data = load_data()
    
    if current_password != data["password"]:
        return templates.TemplateResponse("change_password.html", {
            "request": request, 
            "error_msg": "❌ 当前密码错误！",
            "success_msg": None
        })

    data["password"] = new_password
    save_data(data)
    return templates.TemplateResponse("change_password.html", {
        "request": request, 
        "error_msg": None,
        "success_msg": "✅ 密码修改成功！"
    })