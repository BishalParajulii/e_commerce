from fastapi import FastAPI, HTTPException , status , Depends
from tortoise.contrib.fastapi import register_tortoise
from tortoise.signals import post_save
from typing import List, Optional, Type
from tortoise import BaseDBAsyncClient

from models import User, Business, user_pydantic, user_pydanticIn
from authentication import *
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm
)


app = FastAPI()


oauth2_schema = OAuth2PasswordBearer(tokenUrl='token')


@app.post('/token')
async def generate_token(request_form:     OAuth2PasswordRequestForm
 = Depends()):
    token =     await token_generator(request_form.username, request_form.password)
    return {"access_token" : token , "token_type" : "bearer"}

async def get_current_user(token: str = Depends(oauth2_schema)):
    try:
        payload = jwt.decode(token , config["SECRET"] , algorithms=['HS256'])
        user = await User.get(id = payload.get("id"))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    return await user
        

@app.post("/user/me")
async def user_login(user: user_pydanticIn = Depends(get_current_user)):
    Business = await Business.get(owner=user)
    return {
        "status" : "ok",
        "data" : {
            "username" : user.username,
            "email" : user.email,
            "verified" : user.is_verified,
            "joined_date" : user.joinded_date.strftime("%b %d %Y")
        }
    }


async def get_current_user(token: str = Depends(oauth2_schema)):
    return {"token" : token}



@app.get("/")
def index():
    return {"message": "hello world"}


# ✅ Signal: create business after user creation
@post_save(User)
async def create_business(
    sender: Type[User],
    instance: User,
    created: bool,
    using_db: Optional[BaseDBAsyncClient],
    update_fields: List[str],
) -> None:
    if created:
        await Business.create(
            business_name=instance.username,
            owner=instance
        )


# ✅ Registration endpoint
@app.post("/registration")
async def user_registration(user: user_pydanticIn):
    # check duplicate email
    if await User.filter(email=user.email).exists():
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    user_data = user.dict()
    user_data["password"] = get_hashed_password(user_data["password"])

    user_obj = await User.create(**user_data)
    new_user = await user_pydantic.from_tortoise_orm(user_obj)

    return {
        "status": "ok",
        "message": f"Welcome {new_user.username}, please verify your email."
    }


# DB init
register_tortoise(
    app,
    db_url="sqlite://db.sqlite3",
    modules={"models": ["models"]},
    generate_schemas=True,
    add_exception_handlers=True,
)
