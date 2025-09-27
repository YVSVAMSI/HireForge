from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import os
from app.services.database import get_database

# Password hashing
# Use pbkdf2_sha256 to avoid native bcrypt backend issues across environments
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class AuthService:
    def __init__(self):
        self.pwd_context = pwd_context
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash a password"""
        return self.pwd_context.hash(password)
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode a JWT token"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError:
            return None
    
    async def register_student(self, email: str, password: str, name: str, branch: str, section: str) -> Dict[str, Any]:
        """Register a new student"""
        db = await get_database()
        
        # Check if user already exists
        existing_user = await db.database.users.find_one({"email": email})
        if existing_user:
            raise ValueError("Email already registered")
        
        # Hash password
        hashed_password = self.get_password_hash(password)
        
        # Create user document
        user_doc = {
            "email": email,
            "password": hashed_password,
            "name": name,
            "role": "student",
            "created_at": datetime.utcnow(),
            "is_active": True
        }
        
        # Insert user
        result = await db.database.users.insert_one(user_doc)
        
        # Create student profile
        student_doc = {
            "user_id": str(result.inserted_id),
            "email": email,
            "name": name,
            "branch": branch,
            "section": section,
            "resumes": [],
            "skills": [],
            "analytics": {
                "total_uploads": 0,
                "average_ats_score": 0,
                "skill_gaps": []
            },
            "created_at": datetime.utcnow()
        }
        
        await db.database.students.insert_one(student_doc)
        
        return {
            "id": str(result.inserted_id),
            "email": email,
            "name": name,
            "role": "student"
        }
    
    async def authenticate_student(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate a student"""
        db = await get_database()
        
        # Find user
        user = await db.database.users.find_one({"email": email, "role": "student"})
        if not user:
            return None
        
        # Verify password
        if not self.verify_password(password, user["password"]):
            return None
        
        # Note: Avoid returning raw Mongo documents to prevent ObjectId serialization issues
        return {
            "id": str(user["_id"]),
            "email": user["email"],
            "name": user["name"],
            "role": "student"
        }
    
    async def authenticate_admin(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate an admin"""
        db = await get_database()
        
        # Find admin user
        admin = await db.database.users.find_one({"email": email, "role": "admin"})
        if not admin:
            return None
        
        # Verify password
        if not self.verify_password(password, admin["password"]):
            return None
        
        return {
            "id": str(admin["_id"]),
            "email": admin["email"],
            "name": admin["name"],
            "role": "admin"
        }
    
    async def create_admin_user(self, email: str, password: str, name: str) -> Dict[str, Any]:
        """Create an admin user"""
        db = await get_database()
        
        # Check if admin already exists
        existing_admin = await db.database.users.find_one({"email": email})
        if existing_admin:
            raise ValueError("Admin already exists")
        
        # Hash password
        hashed_password = self.get_password_hash(password)
        
        # Create admin document
        admin_doc = {
            "email": email,
            "password": hashed_password,
            "name": name,
            "role": "admin",
            "created_at": datetime.utcnow(),
            "is_active": True
        }
        
        # Insert admin
        result = await db.database.users.insert_one(admin_doc)
        
        return {
            "id": str(result.inserted_id),
            "email": email,
            "name": name,
            "role": "admin"
        }

# Global auth service instance
auth_service = AuthService()
