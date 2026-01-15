from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, status


password_hash = PasswordHash.recommended()

SECRET_KEY = "9e91cdd7850e8d8362cd9cab7cad6d191a81b5d4e0732bb4c5b5eb50fe24ccf5"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

# def create_access_token(data: dict, expires_delta: timedelta | None = None):
#     to_encode = data.copy()
#     if expires_delta:
#         expire = datetime.now(timezone.utc) + expires_delta
#     else:
#         expire = datetime.now(timezone.utc) + timedelta(minutes=15)
#     to_encode.update({"exp": expire})
#     encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
#     return encoded_jwt

def create_access_token(*, subject: str, extra: dict | None = None):
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    data = {"sub": subject, "iat": int(now.timestamp()), "exp": int(expire.timestamp())}
    if extra:
        data.update(extra)

    token = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

    return token