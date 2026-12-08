
import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google.genai import errors

from analyzer import analyze_request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="BriefReady API",
    description="Turn vague project requests into clear, actionable briefs.",
    version="1.0.0"
)

# Local development + deployed frontend URLs
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

frontend_urls = os.getenv("FRONTEND_URLS", "")
if frontend_urls:
    allowed_origins.extend(
        url.strip()
        for url in frontend_urls.split(",")
        if url.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    request: str = Field(min_length=20, max_length=12000)


@app.get("/")
def home():
    return {
        "message": "Welcome to BriefReady API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "BriefReady Backend"
    }


@app.post("/analyze")
def analyze(payload: AnalyzeRequest):
    try:
        result = analyze_request(payload.request)
        return result.model_dump()

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except RuntimeError:
        logger.exception("Both AI providers failed.")
        raise HTTPException(
            status_code=503,
            detail="AI services are temporarily unavailable. Please try again shortly."
        )

    except errors.APIError as exc:
        logger.exception("Gemini API error.")

        status_code = getattr(exc, "code", None)

        if status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="AI request limit reached. Please wait before trying again."
            )

        if status_code in {500, 502, 503, 504}:
            raise HTTPException(
                status_code=503,
                detail="AI service is temporarily unavailable. Please try again shortly."
            )

        raise HTTPException(
            status_code=502,
            detail="AI provider returned an error. Please try again."
        )

    except Exception:
        logger.exception("Unexpected analysis error.")
        raise HTTPException(
            status_code=500,
            detail="Analysis failed. Please try again."
        )
