"""MedVision AI API application and local database initialization."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.api.auth import router as auth_router
from app.api.patients import router as patients_router
from app.core.database import Base, SessionLocal, engine
from app.models.models import Role, User
from app.security import hash_password
from app.settings import (
    APP_ENV,
    BOOTSTRAP_ADMIN_EMAIL,
    BOOTSTRAP_ADMIN_PASSWORD,
    JWT_SECRET_KEY,
)

# Register all task-wise entities before creating the local schema.
import app.models.models  # noqa: F401,E402

logger = logging.getLogger("medvision")

if APP_ENV.lower() == "production" and not JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY must be configured in production.")

ROLE_SEEDS = (
    ("admin", "Administrator", "Manages users and patient records."),
    ("radiologist", "Radiologist", "Reviews imaging and patient records."),
    (
        "healthcare_professional",
        "Healthcare Professional",
        "Creates and reviews patient records.",
    ),
)


def _seed_roles(db: Session) -> None:
    for name, display_name, description in ROLE_SEEDS:
        role = db.query(Role).filter(Role.name == name).first()
        if role is None:
            db.add(
                Role(
                    name=name,
                    display_name=display_name,
                    description=description,
                    permissions_json=[],
                )
            )
    db.commit()


def _bootstrap_admin(db: Session) -> None:
    if not BOOTSTRAP_ADMIN_EMAIL and not BOOTSTRAP_ADMIN_PASSWORD:
        return
    if not BOOTSTRAP_ADMIN_EMAIL or not BOOTSTRAP_ADMIN_PASSWORD:
        raise RuntimeError(
            "Set both MEDVISION_BOOTSTRAP_ADMIN_EMAIL and "
            "MEDVISION_BOOTSTRAP_ADMIN_PASSWORD, or leave both blank."
        )
    if len(BOOTSTRAP_ADMIN_PASSWORD) < 8:
        raise RuntimeError("Bootstrap admin password must be at least 8 characters.")
    existing = db.query(User).filter(User.email == BOOTSTRAP_ADMIN_EMAIL).first()
    if existing:
        return
    admin_role = db.query(Role).filter(Role.name == "admin").one()
    db.add(
        User(
            email=BOOTSTRAP_ADMIN_EMAIL,
            full_name="MedVision Administrator",
            hashed_password=hash_password(BOOTSTRAP_ADMIN_PASSWORD),
            role_id=admin_role.id,
            department="Diagnostic Radiology",
            license_number="",
            is_active=True,
        )
    )
    db.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        _seed_roles(db)
        _bootstrap_admin(db)
    yield


app = FastAPI(
    title="MedVision AI API",
    description="Local patient management API and development scaffold.",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(patients_router, prefix="/api")


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Report that the API process is ready."""
    return {"status": "ok", "service": "medvision-ai-api"}
