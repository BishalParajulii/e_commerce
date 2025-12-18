from fastapi import FastAPI , Request
from tortoise.contrib.fastapi import register_tortoise
from tortoise.signals import post_save
from typing import List, Optional, Type
from tortoise import BaseDBAsyncClient
from fastapi.responses import HTMLResponse

from models import (
    User,
    Business,
    user_pydantic,
    user_pydanticIn,
    business_pydantic,
)
from auth import get_hashed_password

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
    if not created:
        return

    # ✅ Provide required fields
    await Business.create(
        business_name=f"{instance.username}_store",
        city="Unknown",
        region="Unknown",
        owner=instance,
    )
    
    

@app.get('/verification', response_class=HTMLResponse)
async def email_verification(request: Request, token:str):
    
    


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
