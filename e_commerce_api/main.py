from fastapi import (
    FastAPI,
    HTTPException,
    status,
    Depends,
    File,
    UploadFile
)
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles

from tortoise.contrib.fastapi import register_tortoise
from tortoise.signals import post_save
from tortoise import BaseDBAsyncClient
from typing import List, Optional, Type

from models import User, Business, user_pydantic, user_pydanticIn , Product
from authentication import (
    jwt,
    config,
    get_hashed_password,
    token_generator
)

import secrets
from PIL import Image
import os


# --------------------------------------------------
# App setup
# --------------------------------------------------
app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Static files
os.makedirs("./static/images", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


# --------------------------------------------------
# Auth utilities
# --------------------------------------------------
async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    try:
        payload = jwt.decode(token, config["SECRET"], algorithms=["HS256"])
        user_id = payload.get("id")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        user = await User.get(id=user_id)
        return user

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


# --------------------------------------------------
# Token endpoint
# --------------------------------------------------
@app.post("/token")
async def generate_token(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    token = await token_generator(
        form_data.username,
        form_data.password
    )
    return {
        "access_token": token,
        "token_type": "bearer"
    }


# --------------------------------------------------
# User info
# --------------------------------------------------
@app.get("/user/me")
async def user_me(user: User = Depends(get_current_user)):
    business = await Business.get(owner=user)
    logo = business.logo

    return {
        "status": "ok",
        "data": {
            "username": user.username,
            "email": user.email,
            "verified": user.is_verified,
            "joined_date": user.joinded_date.strftime("%b %d %Y"),
            "business": business.business_name,
            "logo": business.logo
        }
    }


# --------------------------------------------------
# Profile image upload
# --------------------------------------------------
@app.post("/uploadfile/profile")
async def upload_profile_image(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user)
):
    EXTENSIONS = ["png", "jpg", "jpeg"]
    FILEPATH = "./static/images/"

    extension = file.filename.split(".")[-1].lower()
    if extension not in EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only png, jpg, jpeg allowed"
        )

    token_name = secrets.token_hex(10) + "." + extension
    full_path = FILEPATH + token_name

    content = await file.read()
    with open(full_path, "wb") as f:
        f.write(content)

    img = Image.open(full_path)
    img = img.resize((200, 200))
    img.save(full_path)

    business = await Business.get(owner=user)
    business.logo = token_name
    await business.save()

    return {
        "status": "ok",
        "logo_url": f"http://localhost:8000/static/images/{token_name}"
    }


#--------------------------------------------------
# Upload Products
#--------------------------------------------------
@app.post("/uploadfile/product/{id}")
async def create_upload_product(id: int, file: UploadFile = File(...), user: user_pydantic = Depends(get_current_user)):
    EXTENSIONS = ["png", "jpg", "jpeg"]
    FILEPATH = "./static/images/"

    extension = file.filename.split(".")[-1].lower()
    if extension not in EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only png, jpg, jpeg allowed"
        )

    token_name = secrets.token_hex(10) + "." + extension
    full_path = FILEPATH + token_name

    content = await file.read()
    with open(full_path, "wb") as f:
        f.write(content)

    img = Image.open(full_path)
    img = img.resize((200, 200))
    img.save(full_path)
    
    product = await Product.get(id=id)
    business = await product.business
    owner = await business.owner
    
    if owner == user:
        product.product_image = token_name
        await product.save()
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="not authenticated",
            headers = {"WWW-Authenticate" : "Bearer"}
        )
    file_url = "localhost:8000" + full_path
    return {"ststus" : "ok" , "filename" : file_url}
        
        



# --------------------------------------------------
# Registration
# --------------------------------------------------
@app.post("/registration")
async def user_registration(user: user_pydanticIn):
    if await User.filter(email=user.email).exists():
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    user_data = user.dict()
    user_data["password"] = get_hashed_password(user_data["password"])

    user_obj = await User.create(**user_data)
    await user_pydantic.from_tortoise_orm(user_obj)

    return {
        "status": "ok",
        "message": f"Welcome {user.username}, please verify your email"
    }


# --------------------------------------------------
# Auto create business after user creation
# --------------------------------------------------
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


# --------------------------------------------------
# Root
# --------------------------------------------------
@app.get("/")
def index():
    return {"message": "FastAPI E-commerce API running 🚀"}


# --------------------------------------------------
# DB init
# --------------------------------------------------
register_tortoise(
    app,
    db_url="sqlite://db.sqlite3",
    modules={"models": ["models"]},
    generate_schemas=True,
    add_exception_handlers=True,
)
