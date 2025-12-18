from tortoise import Model , fields
from pydantic import BaseModel
from datetime import datetime
from tortoise.contrib.pydantic import pydantic_model_creator


class User(Model):
    id = fields.IntField(pk=True, index=True)
    username = fields.CharField(max_length=20 , null=False,unique= True)
    email = fields.CharField(max_length=200, null=False , unique = True)
    password = fields.CharField(max_length=100,null=False)
    is_varified = fields.BooleanField(default=False)
    join_date = fields.DatetimeField(default=datetime.utcnow)
    
    
class Business(Model):
    id = fields.IntField(pk=True , index=True)
    business_name = fields.CharField(max_length=20, null=False, unique= True)
    city = fields.CharField(max_length=20, null=False)
    region = fields.CharField(max_length=100, null=False)
    description = fields.TextField(null=True)
    logo = fields.CharField(max_length=200, null=False, default="default.jpg")
    owner = fields.ForeignKeyField("models.User", related_name="business")
    

class Product(Model):
    id = fields.IntField(pk=True, index=True)
    name = fields.CharField(max_length=100, null=False, index=True)
    category = fields.CharField(max_length=30, indec=True)
    original_price = fields.DecimalField(max_digits=10, decimal_places=2)
    new_price = fields.DecimalField(max_digits=10, decimal_places=2)
    discount_precentage = fields.IntField()
    offer_expiration_date = fields.DateField(default=datetime.utcnow)
    product_image = fields.CharField(max_length=100,null=False, default="Default.jpg")
    business_field = fields.ForeignKeyField("models.Business" , related_name="products")
    

user_pydantic = pydantic_model_creator(User, name="User", exclude=("is_varified" , "is_varified" , "join_date"))
user_pydanticIn = pydantic_model_creator(User,name="UserIn", exclude_readonly=True ,exclude=("id", "is_varified", "join_date"))
user_pydanticOut = pydantic_model_creator(User, name="UserOut" , exclude=("password" ))

business_pydantic = pydantic_model_creator(Business, name="Business")
business_pydanticIn = pydantic_model_creator(Business, name="BusinessIn" , exclude_readonly=True)


producy_pydantic = pydantic_model_creator(Product ,name="Product")
producy_pydanticIn = pydantic_model_creator(Product , name="ProductIn" , exclude=("discount_percentage","id"))