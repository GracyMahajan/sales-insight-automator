"""API router for file upload and analysis."""

from fastapi import APIRouter, File, Form, UploadFile, HTTPException, Request
from pydantic import EmailStr, ValidationError
from pydantic import BaseModel

from app.config import settings
from app.security import limiter, validate_file
from app.services.parser import parse_file
from app.services.ai_engine import generate_summary
from app.services.mailer import send_summary_email

router = APIRouter(prefix="/api/v1", tags=["Analysis"])


class HealthResponse(BaseModel):
    status: str
    version: str


class AnalyzeResponse(BaseModel):
    success: bool
    message: str
    summary: str
    filename: str
    email_sent_to: str


class ErrorResponse(BaseModel):
    detail: str


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Returns the health status of the API.",
)
async def health_check():
    return HealthResponse(status="healthy", version="1.0.0")


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        422: {"model": ErrorResponse, "description": "Invalid file type"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Analyze Sales Data",
    description=(
        "Upload a `.csv` or `.xlsx` sales data file along with a recipient email. "
        "The system will parse the data, generate an AI-powered executive summary "
        "using Groq (Llama 3.3), and email the result to the specified address."
    ),
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def analyze_file(
    request: Request,
    file: UploadFile = File(..., description="Sales data file (.csv or .xlsx)"),
    email: str = Form(..., description="Recipient email address"),
):
    """Main endpoint: Upload → Parse → AI Summary → Email."""

    # 1. Validate email
    try:
        # Use Pydantic to validate email format
        from pydantic import validate_email
        validate_email(email)
    except (ValidationError, ValueError):
        raise HTTPException(status_code=400, detail="Invalid email address format.")

    # 2. Validate file
    validate_file(file, settings.MAX_FILE_SIZE_MB)

    try:
        # 3. Parse the uploaded data
        parsed_data = await parse_file(file)

        # 4. Generate AI summary
        summary = await generate_summary(parsed_data)

        # 5. Send email
        await send_summary_email(email, summary, parsed_data["filename"])

        return AnalyzeResponse(
            success=True,
            message="Analysis complete! The summary has been sent to your email.",
            summary=summary,
            filename=parsed_data["filename"],
            email_sent_to=email,
        )

    except HTTPException:
        raise  # Re-raise HTTP exceptions as-is
    except Exception as e:
        # Log the actual error server-side (in production, use proper logging)
        print(f"[ERROR] Analysis failed: {type(e).__name__}: {e}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your file. Please try again.",
        )
