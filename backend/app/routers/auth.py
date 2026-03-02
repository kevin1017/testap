from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, require_admin
from app.models.models import User
from app.schemas.schemas import (
    LoginRequest,
    RegisterRequest,
    ResponseModel,
    TokenResponse,
    UserOut,
)
from app.services.auth_service import authenticate_user, create_user, get_user_token

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, body.username, body.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    token = get_user_token(user)
    return ResponseModel(data=TokenResponse(access_token=token).model_dump())


@router.post("/register")
def register(
    body: RegisterRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    existing = db.query(User).filter(User.username == body.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    user = create_user(db, body.username, body.password, body.role)
    return ResponseModel(data=UserOut.model_validate(user).model_dump())


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return ResponseModel(data=UserOut.model_validate(current_user).model_dump())
