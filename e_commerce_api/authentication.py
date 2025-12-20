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

async def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


async def authenticate_user(username,password):
    user = await User.get(username = username)
    
    if user and verify_password(password, user.password):
        return user
    
    return False
        

async def token_generator(username: str , password: str):
    user = await authenticate_user(username,password)
    
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHENTICATE , detail="Invalid Username or Password" , headers={"WWW-Authenticate" : "Bearer"})
    
    token_data = {
        "id" : user.id,
        "username" : user.username,
    }
    
    token = jwt.encode(token_data, config['SECRET'])
    
    return token