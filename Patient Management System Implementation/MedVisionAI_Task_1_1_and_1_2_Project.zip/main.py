"""Minimal FastAPI entry point for the Task 1.1 development scaffold."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="MedVision AI API",
    description="Local development API scaffold for the MedVision AI project.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Report that the API process is ready."""
    return {"status": "ok", "service": "medvision-ai-api"}

