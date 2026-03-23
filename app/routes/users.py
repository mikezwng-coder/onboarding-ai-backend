from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..schemas import SignInRequest, UserCreate, UserResponse, UserUpdate
from ..services.passwords import hash_password, verify_password
from ..user_utils import sync_profile_complete

router = APIRouter()


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def _clean_optional(value: str | None) -> str | None:
    return (value or "").strip() or None


def _get_user_or_404(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/signup", response_model=UserResponse)
def signup(payload: UserCreate, db: Session = Depends(get_db)):
    email = _normalize_email(str(payload.email))
    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        company=_clean_optional(payload.company),
        role=_clean_optional(payload.role),
    )
    sync_profile_complete(user)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="An account with this email already exists. Sign in instead.",
        )
    db.refresh(user)
    return user


@router.post("/signin", response_model=UserResponse)
def signin(payload: SignInRequest, db: Session = Depends(get_db)):
    email = _normalize_email(str(payload.email))
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return user


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    return _get_user_or_404(db, user_id)


@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, payload: UserUpdate, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, user_id)

    data = payload.model_dump(exclude_unset=True)
    if "name" in data and data["name"] is not None:
        user.name = data["name"].strip()
    if "email" in data and data["email"] is not None:
        user.email = _normalize_email(str(data["email"]))
    if "company" in data:
        user.company = _clean_optional(data["company"])
    if "role" in data:
        user.role = _clean_optional(data["role"])

    if not (user.company or "").strip() or not (user.role or "").strip():
        raise HTTPException(
            status_code=400,
            detail="Company and role are required before saving your profile.",
        )

    sync_profile_complete(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email already in use")
    db.refresh(user)
    return user
