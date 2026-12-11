from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import re

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.deps import ApiError, SessionDependency
from api.schemas import (
    AdminUserOut,
    AuthUserOut,
    LoginOut,
    LoginRequest,
    SignupOut,
    SignupRequest,
)
from db.models import AuthSession, User

router = APIRouter()
_password_hasher = PasswordHasher()
_bearer_scheme = HTTPBearer(auto_error=False)
_SESSION_DURATION = timedelta(hours=12)
_SIGNUP_MESSAGE = (
    "Your access request was submitted. An administrator must approve it before you can sign in."
)
_EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _auth_error() -> ApiError:
    return ApiError(
        401,
        "AUTHENTICATION_REQUIRED",
        "Sign in with an approved account to access this resource.",
    )


def require_authenticated_user(
    session: SessionDependency,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _auth_error()

    auth_session = session.scalar(
        select(AuthSession).where(
            AuthSession.token_hash == _hash_token(credentials.credentials),
            AuthSession.revoked_at.is_(None),
            AuthSession.expires_at > _utc_now(),
        )
    )
    user = session.get(User, auth_session.user_id) if auth_session else None
    if user is None or user.status != "approved":
        raise _auth_error()
    return user


def require_admin(user: User = Depends(require_authenticated_user)) -> User:
    if user.role != "admin":
        raise ApiError(403, "ADMIN_REQUIRED", "Administrator access is required.")
    return user


admin_router = APIRouter(dependencies=[Depends(require_admin)])


def _user_output(user: User) -> AuthUserOut:
    return AuthUserOut(
        user_id=user.user_id,
        email=user.email,
        role=user.role,
        status=user.status,
    )


def _normalize_admin_email(email: str) -> str:
    normalized = email.strip().lower()
    if len(normalized) > 320 or not _EMAIL_PATTERN.fullmatch(normalized):
        raise ValueError("Enter a valid email address.")
    return normalized


def create_initial_admin(session: Session, email: str, password: str) -> User:
    normalized_email = _normalize_admin_email(email)
    if len(password) < 12 or len(password) > 256:
        raise ValueError("The password must be between 12 and 256 characters.")
    if session.scalar(select(User.user_id).where(User.role == "admin")) is not None:
        raise ValueError("An administrator already exists.")
    if session.scalar(select(User.user_id).where(User.email == normalized_email)) is not None:
        raise ValueError("That email address already belongs to an account.")

    user = User(
        email=normalized_email,
        password_hash=_password_hasher.hash(password),
        role="admin",
        status="approved",
        reviewed_at=_utc_now(),
    )
    session.add(user)
    session.flush()
    return user


@router.post("/api/v1/auth/signup", response_model=SignupOut, status_code=201)
def signup(payload: SignupRequest, session: SessionDependency) -> SignupOut:
    user = User(
        email=payload.email,
        password_hash=_password_hasher.hash(payload.password),
        role="member",
        status="pending",
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        existing = session.scalar(
            select(User.user_id).where(User.email == payload.email)
        )
        if existing is None:
            raise error
    return SignupOut(message=_SIGNUP_MESSAGE)


@router.post("/api/v1/auth/login", response_model=LoginOut)
def login(payload: LoginRequest, session: SessionDependency) -> LoginOut:
    user = session.scalar(select(User).where(User.email == payload.email))
    if user is None:
        raise ApiError(401, "INVALID_CREDENTIALS", "Email or password is incorrect.")
    try:
        valid_password = _password_hasher.verify(user.password_hash, payload.password)
    except VerificationError:
        valid_password = False
    if not valid_password:
        raise ApiError(401, "INVALID_CREDENTIALS", "Email or password is incorrect.")
    if user.status == "pending":
        raise ApiError(
            403,
            "ACCOUNT_PENDING_APPROVAL",
            "Your account is waiting for administrator approval.",
        )
    if user.status != "approved":
        raise ApiError(
            403,
            "ACCOUNT_NOT_APPROVED",
            "This account is not approved to sign in.",
        )

    token = secrets.token_urlsafe(32)
    expires_at = _utc_now() + _SESSION_DURATION
    session.add(
        AuthSession(
            user_id=user.user_id,
            token_hash=_hash_token(token),
            expires_at=expires_at,
        )
    )
    session.commit()
    return LoginOut(
        access_token=token,
        expires_at=expires_at,
        user=_user_output(user),
    )


@router.get("/api/v1/auth/me", response_model=AuthUserOut)
def current_user(user: User = Depends(require_authenticated_user)) -> AuthUserOut:
    return _user_output(user)


@router.post("/api/v1/auth/logout")
def logout(
    session: SessionDependency,
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    user: User = Depends(require_authenticated_user),
) -> dict[str, str]:
    auth_session = session.scalar(
        select(AuthSession).where(
            AuthSession.token_hash == _hash_token(credentials.credentials),
            AuthSession.user_id == user.user_id,
            AuthSession.revoked_at.is_(None),
        )
    )
    if auth_session is not None:
        auth_session.revoked_at = _utc_now()
        session.commit()
    return {"status": "logged_out"}


@admin_router.get(
    "/api/v1/admin/user-requests", response_model=list[AdminUserOut]
)
def list_user_requests(
    session: SessionDependency,
    status: str = Query(default="pending", pattern="^(pending|approved|rejected|disabled)$"),
) -> list[AdminUserOut]:
    users = session.scalars(
        select(User).where(User.status == status).order_by(User.created_at, User.user_id)
    )
    return [
        AdminUserOut(
            user_id=user.user_id,
            email=user.email,
            status=user.status,
            created_at=user.created_at,
        )
        for user in users
    ]


def _review_request(
    user_id: int, reviewer: User, status: str, session: Session
) -> AdminUserOut:
    user = session.get(User, user_id)
    if user is None:
        raise ApiError(404, "USER_NOT_FOUND", "The requested user was not found.")
    if user.role != "member" or user.status != "pending":
        raise ApiError(
            409,
            "USER_REQUEST_ALREADY_REVIEWED",
            "Only pending member requests can be reviewed.",
        )
    user.status = status
    user.reviewed_by_id = reviewer.user_id
    user.reviewed_at = _utc_now()
    session.commit()
    return AdminUserOut(
        user_id=user.user_id,
        email=user.email,
        status=user.status,
        created_at=user.created_at,
    )


@admin_router.post(
    "/api/v1/admin/user-requests/{user_id}/approve", response_model=AdminUserOut
)
def approve_user_request(
    user_id: int,
    session: SessionDependency,
    admin: User = Depends(require_admin),
) -> AdminUserOut:
    return _review_request(user_id, admin, "approved", session)


@admin_router.post(
    "/api/v1/admin/user-requests/{user_id}/reject", response_model=AdminUserOut
)
def reject_user_request(
    user_id: int,
    session: SessionDependency,
    admin: User = Depends(require_admin),
) -> AdminUserOut:
    return _review_request(user_id, admin, "rejected", session)
