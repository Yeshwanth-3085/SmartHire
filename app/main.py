"""
SmartHire - AI Powered Interview And Resume Analyzer
Main FastAPI application entry point.
"""
from fastapi import FastAPI, WebSocket, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, JSONResponse
from contextlib import asynccontextmanager
from app.config import STATIC_DIR, TEMPLATES_DIR, MEDIA_DIR
from app.database import create_db_and_tables
from app.api.job_roles import router as job_roles_router
from app.api.candidates import router as candidates_router
from app.api.interviews import router as interviews_router
from app.api.dashboard import router as dashboard_router
from app.websocket.interview_handler import handle_interview

# ─── Hardcoded admin credentials (simple auth) ───
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "smarthire123"
ADMIN_TOKEN = "smarthire-admin-session-token"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    create_db_and_tables()
    yield


app = FastAPI(
    title="SmartHire",
    description="AI Powered Interview And Resume Analyzer",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/media", StaticFiles(directory=str(MEDIA_DIR)), name="media")

# Templates
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# API Routers
app.include_router(job_roles_router)
app.include_router(candidates_router)
app.include_router(interviews_router)
app.include_router(dashboard_router)


# ─── Auth Helper ───
def is_admin(request: Request) -> bool:
    """Check if the request has a valid admin session cookie."""
    return request.cookies.get("admin_session") == ADMIN_TOKEN


# ─── WebSocket Endpoint ───
@app.websocket("/ws/interview/{interview_id}")
async def websocket_interview(websocket: WebSocket, interview_id: int):
    """WebSocket endpoint for real-time interview sessions."""
    await handle_interview(websocket, interview_id)


# ═══════════════════════════════════════════════
# ─── Landing Page ───
# ═══════════════════════════════════════════════

@app.get("/")
async def landing_page(request: Request):
    """Landing page with Admin / Applicant choice."""
    return templates.TemplateResponse(request=request, name="landing.html")


# ═══════════════════════════════════════════════
# ─── Admin Routes ───
# ═══════════════════════════════════════════════

@app.get("/admin/login")
async def admin_login_page(request: Request):
    """Admin login page."""
    if is_admin(request):
        return RedirectResponse(url="/admin/dashboard", status_code=302)
    return templates.TemplateResponse(request=request, name="admin_login.html")


@app.post("/admin/login")
async def admin_login(request: Request, username: str = Form(...), password: str = Form(...)):
    """Handle admin login form submission."""
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        response = RedirectResponse(url="/admin/dashboard", status_code=302)
        response.set_cookie(
            key="admin_session",
            value=ADMIN_TOKEN,
            httponly=True,
            max_age=86400,  # 24 hours
        )
        return response
    return JSONResponse(
        status_code=401,
        content={"error": "Invalid username or password."},
    )


@app.get("/admin/logout")
async def admin_logout():
    """Log out the admin."""
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("admin_session")
    return response


@app.get("/admin/dashboard")
async def admin_dashboard_page(request: Request):
    """Admin dashboard — stats + recent interviews."""
    if not is_admin(request):
        return RedirectResponse(url="/admin/login", status_code=302)
    return templates.TemplateResponse(request=request, name="dashboard.html")


@app.get("/admin/job-roles")
async def admin_job_roles_page(request: Request):
    """Admin job roles management page."""
    if not is_admin(request):
        return RedirectResponse(url="/admin/login", status_code=302)
    return templates.TemplateResponse(request=request, name="job_roles.html")


@app.get("/admin/candidates")
async def admin_candidates_page(request: Request):
    """Admin candidates page."""
    if not is_admin(request):
        return RedirectResponse(url="/admin/login", status_code=302)
    return templates.TemplateResponse(request=request, name="candidates.html")


@app.get("/admin/interview/{interview_id}/report")
async def admin_report_page(request: Request, interview_id: int):
    """Admin interview report page."""
    if not is_admin(request):
        return RedirectResponse(url="/admin/login", status_code=302)
    return templates.TemplateResponse(
        request=request,
        name="admin_report.html",
        context={"request": request, "interview_id": interview_id},
    )


# ═══════════════════════════════════════════════
# ─── Applicant Routes ───
# ═══════════════════════════════════════════════

@app.get("/apply")
async def apply_page(request: Request):
    """Applicant page — upload resume, select role, start interview."""
    return templates.TemplateResponse(request=request, name="apply.html")


@app.get("/interview/{interview_id}")
async def interview_room_page(request: Request, interview_id: int):
    """Interview room page (accessible to both admin and applicant)."""
    return templates.TemplateResponse(
        request=request,
        name="interview_room.html",
        context={"interview_id": interview_id},
    )


@app.get("/interview/{interview_id}/report")
async def report_page(request: Request, interview_id: int):
    """Interview report page (public access for applicant post-interview)."""
    return templates.TemplateResponse(
        request=request,
        name="report.html",
        context={"request": request, "interview_id": interview_id},
    )
