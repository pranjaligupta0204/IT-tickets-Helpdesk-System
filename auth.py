import os
import bcrypt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt, JWTError

# stateless authentication token
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

#1 hour access 
ACCESS_TOKEN_EXPIRE_MINUTES= int(
    os.getenv(
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        "60" 
    )
)

bearer_scheme = HTTPBearer()

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(password : str, hashed_password : str) -> bool:
    try :
        return bcrypt.checkpw(password.encode("utf-8"),hashed_password.encode("utf-8"))
    except (ValueError, TypeError):
        return False

def create_access_token(data:dict)->str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(credentials:HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        employee_id = payload.get("employee_id")
        email = payload.get("email")
        if employee_id is None or email is None:
            raise HTTPException(status_code = status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return {"employee_id":employee_id,"email":email}

    except JWTError:
        raise HTTPException(status_code=401,detail ="Invalid or expired token")
