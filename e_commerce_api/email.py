from fastapi import (BackgroundTasks, UploadFile, File, Form, Depends, HTTPException, status)
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from dotenv import dotenv_values
from _pydantic import BaseModel, EmailStr
from typing import List
from .models import User
import jwt


cred_config = dotenv_values(".env")

conf = ConnectionConfig(
    MAIL_USERNAME = cred_config["EMAIL"],
    MAIL_PASSWORD = cred_config["PASS"],
    MAIL_FROM = cred_config["EMAIL"],
    MAIL_PORT = 587,
    MAIL_SERVER = "smtp.gmail.com",
    MAIL_TLS = True,
    MAIL_SSL = True,
    USE_CREDENTIALS = True
)


class EmailSchema(BAseModel):
    email: list[EmailStr]
    
    
async def send_email(email: EmailSchema, instance: User):
    token_data = {
        "id" : instance.id,
        "username" : instance.username,
        
    }
    token = jwt.encode(token_data, cred_config["secret"] , algorithm='HS256')
    
    template = f"""
    
    <Doctype HTML>
    <html>
        <head>
        </head>
        <body>
        <div style="display: flex; align-items: center; justify-content : center; flex-direction: column;">
            <h3>Account Verification</h3>
            <br>
            <p>Thanks for choosing Us. Please click on button below to verify.</p>
            <a style="margin-top:1rem; padding:1rem; border-radious:1rem; font-size:1rem; background:#345644; color:white; " href="http://localhost:8000/verification/?token={token}"></a>
        </div>
        </body>
    <html>
    """
    
    message = MessageSchema(
        subject="Test",
        recipinets = email, 
        body= template,
        subtype = "html"
    )
    
    fm = FastMail(conf)
    await fm.send_message(message=message)