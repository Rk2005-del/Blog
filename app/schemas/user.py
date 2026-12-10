from pydantic import BaseModel,EmailStr,Field,ConfigDict
from datetime import datetime

class Usercreate(BaseModel):
    email:EmailStr
    password:str

class UserOut(BaseModel):
    id:int
    email:EmailStr
    role:str
    created_at:datetime
    updated_at:datetime
    class config:
        from_attributes=True

# after login we send response by token,validate the user
class ResponseToken(BaseModel):
    access_token:str
    token_type:str=Field(default='bearer')
    user_id:int
    role:str
    email:EmailStr
