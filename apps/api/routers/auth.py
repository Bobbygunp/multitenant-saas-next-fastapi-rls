from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlmodel import Session, select

from api.db import get_session
from api.core.deps import get_current_user
from api.core.audit import log_action
from api.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from api.core.security import get_password_hash, verify_password, create_access_token
from api.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register")
def register(data: RegisterRequest, session: Session = Depends(get_session)):
    #check if the email already exists or not
    existing = session.exec(select(User).where(User.email == data.email)).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email is already registered"
        )
    
    #Create a new user to store in the database
    user = User(
        email=data.email,
        password_hash=get_password_hash(data.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    # Audit (system-scope) — no tenant context
    log_action(
        session,
        tenant_id=None,  # system scope; not tenant-specific
        user_id=user.id,
        action="auth.registered",
        entity_type="user",
        entity_id=user.id,
        meta={"email": user.email},
    )
    session.commit()

    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at
    }

@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, response: Response, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == data.email)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    token = create_access_token(subject=str(user.id))
    # Set httpOnly cookie for production; frontend can still read token from response if desired
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,  # set True behind HTTPS in prod
        samesite="lax",
        path="/",
    )
    # Audit (system-scope) — no tenant context
    log_action(
        session,
        tenant_id=None,
        user_id=user.id,
        action="auth.login",
        entity_type="user",
        entity_id=user.id,
    )
    session.commit()
    return TokenResponse(access_token=token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    # Remove auth cookie (httpOnly) and log system-scope logout
    response.delete_cookie(key="access_token", path="/")
    log_action(
        session,
        tenant_id=None,
        user_id=user.id,
        action="auth.logout",
        entity_type="user",
        entity_id=user.id,
    )
    session.commit()
    return
