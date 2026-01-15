from typing import Annotated
from fastapi import Header, HTTPException, Depends, Request
from fastapi.security import OAuth2PasswordBearer
import jwt
from jwt.exceptions import InvalidTokenError
from sqlmodel import Session, select
from sqlalchemy import text

from api.models.user import User
from api.core.security import SECRET_KEY, ALGORITHM
from api.db import get_session
from api.models.membership import Membership


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

def get_tenant_id(
        x_tenant_id: Annotated[int | None, Header(alias="X-Tenant-ID")] = None
) -> int:
    if x_tenant_id is None:
        raise HTTPException(status_code=400, detail="Missing X-Tenant-ID header")
    return x_tenant_id

# def get_current_user(
#     token: Annotated[str, Depends(oauth2_scheme)],
#     session: Session = Depends(get_session),
# ) -> User:
#     try:
#         payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
#         user_id = payload.get("sub")
#         if not user_id:
#             raise HTTPException(status_code=401, detail="Invalid token")
#     except JWTError:
#         raise HTTPException(status_code=401, detail="Invalid token")

#     user = session.exec(select(User).where(User.id == int(user_id))).first()
#     if not user:
#         raise HTTPException(status_code=401, detail="User not found")

#     return user

def get_current_user(
        token: Annotated[str | None, Depends(oauth2_scheme)] = None,
        request: Request = None,
        session: Session = Depends(get_session),
) -> User:
    # credentials_exception = HTTPException(
    #     status_code=status.HTTP_401_UNAUTHORIZED,
    #     detail="Could not validate credentials",
    #     headers={"WWW-Authenticate": "Bearer"},
    # )
    raw_token = token
    if not raw_token and request is not None:
        raw_token = request.cookies.get("access_token")

    if not raw_token:
        raise HTTPException(status_code=401, detail="Missing credentials")

    try:
        payload = jwt.decode(raw_token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = session.exec(select(User).where(User.id == int(user_id))).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

def require_tenant_member(
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    membership = session.exec(
        select(Membership).where(
            Membership.tenant_id == tenant_id,
            Membership.user_id == user.id
        )
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="Not a memeber of this tenant"
        )
    
    session.exec(select(1))
    session.execute(text(f"SET LOCAL app.tenant_id = {tenant_id}"))
    
    return membership

def set_tenant_context(
    tenant_id: int = Depends(get_tenant_id),
    session: Session = Depends(get_session),
):
    # Set the tenant context without enforcing membership (useful for invite acceptance)
    session.exec(select(1))
    session.execute(text(f"SET LOCAL app.tenant_id = {tenant_id}"))
    return tenant_id

def require_role(allowed: list[str]):
    def _checker(
        membership: Membership = Depends(require_tenant_member),
    ) -> Membership:
        if membership.role not in allowed:
            raise HTTPException(status_code=403, detail="Insufficient role for this action")
        return membership

    return _checker
