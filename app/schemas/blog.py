from datetime import datetime
from pydantic import BaseModel, Field,ConfigDict,EmailStr
from typing import Optional


# ...  means required ban jati hai
class BlogCreate(BaseModel):
    title:str=Field(...,min_length=1,max_length=100,example="My first Blog Post")
    content:str=Field(...,min_length=1,max_length=100,example="This is content of my first blog post")

class BlogOut(BaseModel):
    id:int
    title:str
    slug:str
    author_id:int
    content:str
    created_at:datetime
    updated_at:datetime
    # from update true means no update in schema code
    class Config:
       from_attributes=True


class BlogUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100, example="Updated Blog Title")
    content: Optional[str] = Field(None, min_length=1, max_length=5000, example="Updated blog content")

class PaginationParams(BaseModel):
     skip:int=Field(0,ge=0)
     limit:int=Field(10,ge=1,le=100)
class PaginatedResponse(BaseModel):
    items:list
    total:int
    skip:int
    limit:int
    has_more:bool

class DeleteBlogResponse(BaseModel):
    message:str
    deletedblog:BlogOut
