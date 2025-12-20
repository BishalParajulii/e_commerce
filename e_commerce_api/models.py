from tortoise import Model, fields
from datetime import datetime
from tortoise.contrib.pydantic import pydantic_model_creator


class User(Model):
    id = fields.IntField(pk=True)
    username = fields.CharField(max_length=20, unique=True)
    email = fields.CharField(max_length=200, unique=True)
    password = fields.CharField(max_length=100)
    is_verified = fields.BooleanField(default=False)
    join_date = fields.DatetimeField(auto_now_add=True)


class Business(Model):
    id = fields.IntField(pk=True)
    business_name = fields.CharField(max_length=50, unique=True)
    city = fields.CharField(max_length=20, default="Unknown")
    region = fields.CharField(max_length=50, default="Unknown")
    description = fields.TextField(null=True)
    logo = fields.CharField(max_length=200, default="default.jpg")
    owner = fields.ForeignKeyField("models.User", related_name="business")


class Product(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100, index=True)
    category = fields.CharField(max_length=30, index=True)
    original_price = fields.DecimalField(max_digits=10, decimal_places=2)
    new_price = fields.DecimalField(max_digits=10, decimal_places=2)
    discount_percentage = fields.IntField()
    offer_expiration_date = fields.DateField()
    product_image = fields.CharField(max_length=100, default="default.jpg")
    business = fields.ForeignKeyField("models.Business", related_name="products")


# Pydantic
user_pydantic = pydantic_model_creator(
    User, name="User", exclude=("password",)
)
user_pydanticIn = pydantic_model_creator(
    User, name="UserIn", exclude_readonly=True, exclude=("is_verified", "join_date")
)
