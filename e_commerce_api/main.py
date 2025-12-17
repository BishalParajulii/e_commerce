from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise
from models import *
from auth import *

from tortoise.signals import post_save
from typing import List ,Optional , Type
from tortoise import BaseDBAsyncClient

app = FastAPI()

@app.get("/")
def index():
    return {"message" : "hello world"}

@post_save(User)
async def create_business(
    sendr: "Type[User]",
    instance: User,
    created: bool,
    using_db: "Optional[BaseDBAsyncClient]",
    update_fields: List[str],
)-> None:
    if created:
        Business_obj = await Business.create(
            business_name = instance.username, owner= instance
        )
        await business_pydantic.from_tortoise_orm(Business_obj)
        #send email


@app.post("/registration")
async def user_registration(user: user_pydanticIn):
    user_info = user.dict(exclude_unset=True)
    user_info["password"] = get_hashed_password(user_info["password"])
    user_obj = await User.create(**user_info)
    new_user = await user_pydantic.from_tortoise_orm(user_obj)
    return {"status" : "ok" , "data" : f"Hello {new_user.username}, Thanks for choosing us. Please check for email for verification"}
    


register_tortoise(
    app,
    db_url="sqlite://db.sqlite3",
    modules={"models" : ["models"]},
    generate_schemas=True,
    add_exception_handlers=True
)


