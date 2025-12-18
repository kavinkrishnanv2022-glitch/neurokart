from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import psycopg2
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta

app = FastAPI()

# SECURITY CONFIG
SECRET_KEY = "my_super_secret_key_for_interviews"
ALGORITHM = "HS256"
# This handles the hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# DATABASE CONNECTION
import os

def get_db_connection():
    # Use environment variable 'DB_HOST' if available, otherwise default to 'localhost'
    db_host = os.getenv("DB_HOST", "localhost")
    return psycopg2.connect(
        dbname="neurokart", 
        user="admin", 
        password="password123",
        host=db_host, 
        port="5432"
    )

class UserLogin(BaseModel):
    username: str
    password: str

# HELPER FUNCTIONS
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=60)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# --- ENDPOINTS ---

@app.post("/signup")
def signup(user: UserLogin):
    print(f"📝 Attempting Signup: {user.username}")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    hashed_pw = get_password_hash(user.password)
    print(f"   🔑 Generated Hash: {hashed_pw[:10]}...") 
    
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)", 
            (user.username, hashed_pw)
        )
        conn.commit()
        print("   ✅ User saved to DB successfully")
        return {"message": "User created successfully"}
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        print("   ❌ Error: Username taken")
        raise HTTPException(status_code=400, detail="Username already exists")
    except Exception as e:
        conn.rollback()
        print(f"   ❌ Database Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.post("/login")
def login(user: UserLogin):
    print(f"🔓 Attempting Login: {user.username}")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Check if user exists
    cursor.execute("SELECT password_hash FROM users WHERE username = %s", (user.username,))
    result = cursor.fetchone()
    conn.close()
    
    if result is None:
        print("   ❌ User NOT FOUND in database")
        raise HTTPException(status_code=401, detail="User not found")
    
    stored_hash = result[0]
    print(f"   🔍 Found Hash in DB: {stored_hash[:10]}...")
    
    # 2. Verify Password
    is_valid = verify_password(user.password, stored_hash)
    
    if not is_valid:
        print(f"   ❌ Password Verification FAILED. Input: '{user.password}'")
        raise HTTPException(status_code=401, detail="Incorrect password")
    
    print("   ✅ Password Verified! Issuing Token.")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}