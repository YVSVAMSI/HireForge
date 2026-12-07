from fastapi import Depends, HTTPException, status, Cookie, Header
from typing import Optional
from app.services.jwt_service import jwt_service
from app.services.database import get_database
from bson import ObjectId

async def get_current_user(
    authorization: Optional[str] = Header(None)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if not authorization or not authorization.startswith("Bearer "):
        raise credentials_exception
        
    token = authorization.split(" ")[1]
    
    payload = jwt_service.verify_access_token(token)
    if payload is None:
        raise credentials_exception
        
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
        
    db = await get_database()
    try:
        user = await db.database.users.find_one({"_id": ObjectId(user_id)})
    except Exception:
        raise credentials_exception
        
    if user is None:
        raise credentials_exception
        
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "name": user["name"],
        "role": user.get("role", "student"),
        "profile_setup_completed": user.get("profile_setup_completed", False)
    }


async def require_admin(current_user: dict = Depends(get_current_user)):
    """Ensure the authenticated user has admin privileges."""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user
