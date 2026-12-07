"""Registration, login, logout, and current-user endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import REVOKED_TOKENS, get_current_user, get_db, security_scheme
from app.models.models import Role, User, utc_now
from app.schemas import TokenResponse, UserLogin, UserOut, UserRegister, UserUpdate
from app.security import create_access_token, hash_password, verify_password
from app.utils.audit import log_audit_event

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _user_out(user: User) -> UserOut:
    role = user.role
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role_name=role.name if role else "healthcare_professional",
        role_display_name=role.display_name if role else "Healthcare Professional",
        department=user.department or "",
        license_number=user.license_number or "",
        is_active=bool(user.is_active),
        created_at=user.created_at,
        last_login=user.last_login,
    )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(req: UserRegister, request: Request, db: Session = Depends(get_db)):
    email = str(req.email).strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    role = db.query(Role).filter(Role.name == "healthcare_professional").first()
    if role is None:
        raise HTTPException(status_code=503, detail="User roles are not initialized.")
    user = User(
        email=email,
        full_name=req.full_name.strip(),
        hashed_password=hash_password(req.password),
        role_id=role.id,
        department=req.department.strip(),
        license_number=req.license_number.strip(),
    )
    db.add(user)
    db.flush()
    log_audit_event(db, action="user_registered", request=request, user=user, resource_type="User", resource_id=str(user.id))
    db.commit()
    db.refresh(user)
    return _user_out(user)


@router.post("/login", response_model=TokenResponse)
def login(req: UserLogin, request: Request, db: Session = Depends(get_db)):
    email = str(req.email).strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(req.password, user.hashed_password) or not user.is_active:
        raise HTTPException(status_code=401, detail="Incorrect email or password.", headers={"WWW-Authenticate": "Bearer"})
    user.last_login = utc_now()
    log_audit_event(db, action="user_login", request=request, user=user, resource_type="User", resource_id=str(user.id))
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user.id), user=_user_out(user))


@router.post("/logout")
def logout(
    request: Request,
    credentials=Depends(security_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if credentials:
        REVOKED_TOKENS.add(credentials.credentials)
    log_audit_event(db, action="user_logout", request=request, user=current_user, resource_type="User", resource_id=str(current_user.id))
    db.commit()
    return {"message": "Logged out successfully."}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return _user_out(current_user)


@router.put("/profile", response_model=UserOut)
def update_profile(
    req: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for field, value in req.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(current_user, field, value.strip() if isinstance(value, str) else value)
    db.commit()
    db.refresh(current_user)
    return _user_out(current_user)
