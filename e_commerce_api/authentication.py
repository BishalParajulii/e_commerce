from passlib.context import CryptContext
from fastapi import HTTPException, status
from jose import jwt
from dotenv import dotenv_values
from models import User

config = dotenv_values(".env")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_hashed_password(password: str) -> str:
    return pwd_context.hash(password)


async def verify_token(token: str) -> User:
    try:
        payload = jwt.decode(
            token,
            config["SECRET"],
            algorithms=["HS256"]
        )
        user = await User.get(id=payload["id"])
        return user

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
