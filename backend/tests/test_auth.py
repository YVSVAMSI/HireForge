import pytest
from app.services.auth import AuthService

def test_verify_password():
    auth = AuthService()
    plain = "mypassword123"
    hashed = auth.get_password_hash(plain)
    
    assert auth.verify_password(plain, hashed) is True
    assert auth.verify_password("wrongpassword", hashed) is False

def test_jwt_token_flow():
    auth = AuthService()
    data = {"sub": "student@college.edu", "role": "student"}
    
    token = auth.create_access_token(data)
    assert isinstance(token, str)
    
    decoded = auth.verify_token(token)
    assert decoded is not None
    assert decoded["sub"] == "student@college.edu"
    assert decoded["role"] == "student"

def test_verify_invalid_token():
    auth = AuthService()
    assert auth.verify_token("invalid.token.signature") is None
