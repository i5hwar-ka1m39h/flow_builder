import uuid

from pydantic import BaseModel, EmailStr


class User_create(BaseModel):
    name: str
    email: EmailStr
    password: str


class User_read(BaseModel):
    id: uuid.UUID
    email: EmailStr
    name: str



    model_config = {"from_attributes":True}


