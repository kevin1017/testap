from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.models import User


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


def create_user(db: Session, username: str, password: str, role: str = "user") -> User:
    user = User(
        username=username,
        password_hash=get_password_hash(password),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_token(user: User) -> str:
    return create_access_token({"sub": str(user.id), "role": user.role})


def ensure_default_admin(db: Session, username: str, password: str) -> None:
    existing = db.query(User).filter(User.username == username).first()
    if not existing:
        create_user(db, username, password, role="admin")
