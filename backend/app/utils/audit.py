"""Helpers for appending security and patient-management audit records."""

from typing import Any

from fastapi import Request
from sqlalchemy.orm import Session

from app.models.models import AuditLog, User


def log_audit_event(
    db: Session,
    *,
    action: str,
    request: Request | None = None,
    user: User | None = None,
    resource_type: str = "",
    resource_id: str = "",
    details: dict[str, Any] | None = None,
) -> None:
    role = user.role if user else None
    db.add(
        AuditLog(
            user_id=user.id if user else None,
            user_email=user.email if user else "",
            user_role=role.name if role else "",
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details_json=details or {},
            ip_address=(request.client.host if request and request.client else ""),
            status="success",
        )
    )
