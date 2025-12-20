from fastapi import FastAPI , Request , HTTPException , status
from tortoise.contrib.fastapi import register_tortoise
from tortoise.signals import post_save
from typing import List, Optional, Type
from tortoise import BaseDBAsyncClient
from fastapi.responses import HTMLResponse
from authentication import (get_hashed_password)
from email import *
from models import (
    User,
    Business,
    user_pydantic,
    user_pydanticIn,
    business_pydantic,
)
from auth import get_hashed_password



#templates
from fastapi.templating import Jinja2Templates


app = FastAPI()


@app.get("/")
def index():
    return {"message": "hello world"}


# ✅ SAFE post-save signal (no crash)
@post_save(User)
async def create_business(
    sender: Type[User],
    instance: User,
    created: bool,
    using_db: Optional[BaseDBAsyncClient],
    update_fields: List[str],
) -> None:
    if created:
        business_obj = await Business.created(
            business_name = instance.username,owner = instance
        )
        await business_pydantic.from_tortoise_orm(business_obj)
        
        await send_email([instance.email], instance)
    
    if user and not user.is_verified:
        user.is_verified = True
        await user.save()
        return template.TemplateResponse("verification.html" , {"request": request , "username" : user.username})
    raise HTTPException(
    status_code = status.HTTP_401__UNAUthORIZED,
    detail = "Invalid or expired token",
    headers = {"WWW-Authenticate" : "Bearer"}
)
    


# ✅ CLEAN registration endpoint
@app.post("/registration")
async def user_registration(user: user_pydanticIn):
    user_info = user.dict()

    # hash password
    user_info["password"] = get_hashed_password(user_info["password"])

    # create user
    user_obj = await User.create(**user_info)

    # response serialization
    new_user = await user_pydantic.from_tortoise_orm(user_obj)

    return {
        "status": "ok",
        "message": f"Hello {new_user.username}, thanks for choosing us. "
                   f"Please check your email for verification."
    }


# ✅ Tortoise ORM init
register_tortoise(
    app,
    db_url="sqlite://db.sqlite3",
    modules={"models": ["models"]},
    generate_schemas=True,
    add_exception_handlers=True,
)
