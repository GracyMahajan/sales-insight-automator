"""FastAPI application entry point."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.security import limiter
from app.routers.upload import router as upload_router

# --- App Initialization ---
app = FastAPI(
    title="Sales Insight Automator API",
    description=(
        "🚀 **Rabbitt AI Sales Insight Automator**\n\n"
        "Upload sales data files (.csv or .xlsx) and receive AI-generated "
        "executive briefings delivered straight to your inbox.\n\n"
        "**Flow:** Upload File → AI Analysis (Groq Llama 3.3) → Email Delivery\n\n"
        "---\n\n"
        "### Security\n"
        "- Rate limited to prevent abuse\n"
        "- File type and size validation\n"
        "- CORS protection\n"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "Rabbitt AI Engineering",
        "email": "engineering@rabbitt.ai",
    },
    license_info={
        "name": "MIT",
    },
)

# --- Middleware ---

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Trusted hosts (production hardening)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"],  # Configure for production
)

# Rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# --- Global Exception Handlers ---


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all to prevent stack traces from leaking in production."""
    print(f"[UNHANDLED ERROR] {type(exc).__name__}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )


# --- Routers ---
app.include_router(upload_router)


# --- Root ---
@app.get("/", tags=["Root"], summary="API Root")
async def root():
    return {
        "app": "Sales Insight Automator",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
