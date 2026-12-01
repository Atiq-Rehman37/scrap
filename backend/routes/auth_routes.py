
import os
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from psycopg2.errors import UniqueViolation
from dotenv import load_dotenv

from database.user_repository import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    update_user
)

load_dotenv()

router = APIRouter(prefix="/auth", tags=["Authentication"])

password_hash = PasswordHash.recommended()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)

security = HTTPBearer()


# =========================
# REQUEST SCHEMAS
# =========================

class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UpdateProfileRequest(BaseModel):
    full_name: str
    email: EmailStr


# =========================
# JWT TOKEN
# =========================

def create_access_token(user_id: int):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# =========================
# CURRENT USER
# =========================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = get_user_by_id(user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user


# =========================
# REGISTER
# =========================

@router.post("/register", status_code=201)
def register_user(data: RegisterRequest):

    full_name = data.full_name.strip()
    email = data.email.lower().strip()

    if not full_name:
        raise HTTPException(
            status_code=400,
            detail="Full name is required"
        )

    if len(data.password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 8 characters"
        )

    hashed_password = password_hash.hash(data.password)

    try:
        user = create_user(
            full_name,
            email,
            hashed_password
        )

    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )

    token = create_access_token(user["id"])

    return {
        "message": "Account created successfully",
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }


# =========================
# LOGIN
# =========================

@router.post("/login")
def login_user(data: LoginRequest):

    email = data.email.lower().strip()

    user = get_user_by_email(email)

    if user is None or not password_hash.verify(
        data.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(user["id"])

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"]
        }
    }


# =========================
# GET CURRENT USER
# =========================

@router.get("/me")
def get_me(user: dict = Depends(get_current_user)):
    return user


# =========================
# UPDATE PROFILE
# =========================

@router.put("/me")
def edit_profile(
    data: UpdateProfileRequest,
    user: dict = Depends(get_current_user)
):

    full_name = data.full_name.strip()
    email = data.email.lower().strip()

    if not full_name:
        raise HTTPException(
            status_code=400,
            detail="Full name is required"
        )

    try:
        updated_user = update_user(
            user["id"],
            full_name,
            email
        )

    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="This email is already registered"
        )

    if updated_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "message": "Profile updated successfully",
        "user": updated_user
    }
