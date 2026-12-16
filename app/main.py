from fastapi import Request, Form
from fastapi.responses import RedirectResponse
from fastapi import FastAPI
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from pathlib import Path
import secrets

from app.database import (
    create_database,
    create_users_table,
    get_logs,
    login_user,
    register_user,
    email_exists,
    save_reset_token,
    get_user_by_token,
    reset_password
)

from app.routes import router


# Create FastAPI app
app = FastAPI(title="Enterprise LLM Security Gateway")


# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent


# Static files
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)


# Session middleware
app.add_middleware(
    SessionMiddleware,
    secret_key="enterprise-llm-security-secret"
)


# Templates
templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# Include routes
app.include_router(router)
# =========================
# LOGIN PAGE
# =========================

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "request": request
        }
    )


# Database initialization
@app.on_event("startup")
def startup_event():

    create_database()
    create_users_table()

    print("Database initialized successfully")
# =========================
# LOGIN
# =========================

@app.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):

    user = login_user(
        username,
        password
    )

    if user:

        request.session["user"] = username

        return RedirectResponse(
            "/dashboard",
            status_code=303
        )

    return templates.TemplateResponse(
    request=request,
    name="login.html",
    context={
        "request": request,
        "error": "Invalid username or password"
    }
)

# =========================
# SIGNUP PAGE
# =========================

@app.get("/signup")
def signup_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name ="signup.html",
       context= {
            "request":request
        
        }
    )



# =========================
# CREATE ACCOUNT
# =========================
@app.post("/signup")
def signup(
    fullname: str = Form(...),
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):

    register_user(
        fullname,
        username,
        email,
        password
    )

    return RedirectResponse(
        "/",
        status_code=303
    )

# =========================
# DASHBOARD
# =========================
@app.get("/dashboard")
def dashboard(request: Request):

    if "user" not in request.session:
        return RedirectResponse("/", status_code=303)

    logs = get_logs()

    print("DASHBOARD LOGS:", logs)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "request": request,
            "username": request.session["user"],
            "logs": logs
        }
    )


# =========================
# LOGOUT
# =========================

@app.get("/logout")
def logout(request:Request):

    request.session.clear()


    return RedirectResponse(
        "/",
        status_code=303
    )



# =========================
# FORGOT PASSWORD PAGE
# =========================

@app.get("/forgot-password")
def forgot_password_page(request:Request):

    return templates.TemplateResponse(
        request=request,
        name="forgot_password.html",
        context={
            "request":request,
        }
    )



# =========================
# CREATE RESET TOKEN
# =========================

@app.post("/forgot-password")
def forgot_password(
    
    email:str = Form(...)

):

    if email_exists(email):

        token = secrets.token_hex(8)

        save_reset_token(
            email,
            token
        )

        return RedirectResponse(
            f"/reset-password/{token}",
            status_code=303
        )


    return RedirectResponse(
        "/",
        status_code=303
    )



# =========================
# RESET PASSWORD PAGE
# =========================

@app.get("/reset-password/{token}")
def reset_password_page(
    request:Request,
    token:str
):

    user = get_user_by_token(token)


    if not user:

        return RedirectResponse("/")


    return templates.TemplateResponse(
        request=request,
        name="reset_password.html",
        context={
            "request":request,
            "token":token
        }
    )



# =========================
# RESET PASSWORD
# =========================

@app.post("/reset-password/{token}")
def reset_password_submit(

    token:str,
    password:str = Form(...)

):

    reset_password(
        token,
        password
    )


    return RedirectResponse(
        "/",
        status_code=303
    )