from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, Cookie
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from datetime import datetime
from app.services.database import get_database
from app.services.jwt_service import jwt_service
from app.dependencies import get_current_user
from bson import ObjectId

router = APIRouter()
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def _cookie_settings(request: Request) -> dict:
    """Use cross-site HTTPS cookie attributes in production; relax for localhost."""
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    is_https = proto == "https"
    return {
        "httponly": True,
        "secure": is_https,
        "samesite": "none" if is_https else "lax",
        "path": "/api/auth",
    }

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/register")
async def register(req: RegisterRequest):
    db = await get_database()
    
    # Check if user already exists
    existing = await db.database.users.find_one({"email": req.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists."
        )
    
    hashed_password = pwd_context.hash(req.password)
    
    user_doc = {
        "email": req.email,
        "password": hashed_password,
        "name": req.name,
        "role": "student",
        "profile_setup_completed": False,
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    result = await db.database.users.insert_one(user_doc)
    
    return {
        "message": "User registered successfully",
        "user_id": str(result.inserted_id)
    }

@router.post("/login")
async def login(req: LoginRequest, response: Response, request: Request):
    db = await get_database()
    
    user = await db.database.users.find_one({"email": req.email})
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
        
    if not pwd_context.verify(req.password, user["password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
        
    user_id_str = str(user["_id"])
    
    # Access token
    access_token = jwt_service.create_access_token({
        "sub": user_id_str,
        "role": user.get("role", "student")
    })
    
    # Refresh token
    refresh_token = jwt_service.create_refresh_token()
    refresh_token_hash = jwt_service.hash_refresh_token(refresh_token)
    
    # Store refresh session
    await db.database.user_sessions.insert_one({
        "user_id": user_id_str,
        "refresh_token_hash": refresh_token_hash,
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + __import__("datetime").timedelta(days=30),
        "user_agent": request.headers.get("user-agent", ""),
        "ip_address": request.client.host if request.client else ""
    })
    
    # Update last login
    await db.database.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login_at": datetime.utcnow()}}
    )
    
    # Set HttpOnly cookie
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=30 * 24 * 60 * 60, # 30 days
        **_cookie_settings(request),
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id_str,
            "email": user["email"],
            "name": user["name"],
            "role": user.get("role", "student"),
            "profile_setup_completed": user.get("profile_setup_completed", False)
        }
    }

@router.post("/refresh")
async def refresh_token(request: Request, response: Response, refresh_token: str = Cookie(None)):
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token missing")
        
    db = await get_database()
    token_hash = jwt_service.hash_refresh_token(refresh_token)
    
    session = await db.database.user_sessions.find_one({"refresh_token_hash": token_hash})
    if not session:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
        
    if session.get("expires_at", datetime.utcnow()) < datetime.utcnow():
        await db.database.user_sessions.delete_one({"_id": session["_id"]})
        raise HTTPException(status_code=401, detail="Refresh token expired")
        
    user = await db.database.users.find_one({"_id": ObjectId(session["user_id"])})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    expected_user_id = request.headers.get("x-expected-user-id")
    if expected_user_id and str(user["_id"]) != expected_user_id:
        raise HTTPException(status_code=401, detail="Session belongs to a different account")
        
    # Generate new access token
    access_token = jwt_service.create_access_token({
        "sub": str(user["_id"]),
        "role": user.get("role", "student")
    })
    
    # Rotate refresh token (Security best practice)
    new_refresh_token = jwt_service.create_refresh_token()
    new_token_hash = jwt_service.hash_refresh_token(new_refresh_token)
    
    await db.database.user_sessions.update_one(
        {"_id": session["_id"]},
        {"$set": {
            "refresh_token_hash": new_token_hash,
            "last_used_at": datetime.utcnow()
        }}
    )
    
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        max_age=30 * 24 * 60 * 60,
        **_cookie_settings(request),
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/logout")
async def logout(request: Request, response: Response, refresh_token: str = Cookie(None)):
    if refresh_token:
        db = await get_database()
        token_hash = jwt_service.hash_refresh_token(refresh_token)
        await db.database.user_sessions.delete_many({"refresh_token_hash": token_hash})
        
    cookie_opts = _cookie_settings(request)
    response.delete_cookie(
        key="refresh_token",
        path=cookie_opts["path"],
        samesite=cookie_opts["samesite"],
        secure=cookie_opts["secure"],
    )
    return {"message": "Logged out successfully"}

@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
