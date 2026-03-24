from fastapi import APIRouter, HTTPException, status
from passlib.context import CryptContext
import jwt
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from schemas.user import UserRegister, UserLogin
from db.mongodb import get_database

load_dotenv() 

router = APIRouter()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# --- Password Hashing Setup ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", truncate_error=False)

def get_password_hash(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/api/register")
async def register(user: UserRegister):
    db = get_database()
    users = db.users
    # 1. Check if user already exists
    existing_user = await users.find_one({"email": user.email})
    if existing_user:
        # FastAPI uses "detail" instead of "message" for errors by default
        raise HTTPException(status_code=400, detail="Email is already registered")
    
    # 2. Hash the password and save to database
    hashed_password = get_password_hash(user.password)
    new_user = {
        "name": user.name,
        "email": user.email,
        "password": hashed_password,
        "created_at": datetime.now(timezone.utc)
    }
    await users.insert_one(new_user)
    
    # 3. Generate a JWT Token to log them in immediately
    token = create_access_token({"sub": user.email})
    return {"message": "User registered successfully", "token": token}

@router.post("/api/login")
async def login(user: UserLogin):
    db = get_database()
    users = db.users
    # 1. Find the user in the database
    db_user = await users.find_one({"email": user.email})
    
    # 2. Verify user exists and password is correct
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # 3. Generate JWT Token
    token = create_access_token({"sub": user.email})
    return {"message": "Login successful", "token": token}