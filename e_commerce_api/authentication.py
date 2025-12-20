from passlib.context import CryptContext
from fastapi import HTTPException
import jwt
from dotenv import dotenv_values
from models import User
from fastapi  import status


config_credentials = dotenv_values(".env")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_hashed_password(password):
    return pwd_context.hash(password)

async def very_token(token: str):
    try:
        payload = jwt.decode(token, config_credentials['SECRET'] , algorithms=['HS256'])
        user = await user.get(id=payload.get("id"))
    except:
        raise HTTPException(
            status_code = status.HTTP_401__UNAUthORIZED,
            detail = "Invalid token",
            headers = {"WWW-Authenticate" : "Bearer"}
        )
    return user
        