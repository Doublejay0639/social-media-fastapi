from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Literal
from pydantic.types import conint
from typing_extensions import Annotated
from pydantic import Field


#title str, content str : the post's structure (the data that is expected to be sent by the client to the server)
#validating the data, defining the schema (what the data sent by the frontend should look like) and converting the data entered to the types declared here
class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True

class PostCreate(PostBase): #we created anoda class for creating a post and it just extends/inherits the properties/fields of the PostBase class
    pass


#the response schema for the user
class UserOut(BaseModel): 
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


class Post(PostBase): #the response schema for the post. it inherits from the postbase schema
    id: int
    created_at: datetime
    owner_id: int
    owner: UserOut

    class Config:
        from_attributes = True #from_attributes tells Pydantic to read data from ORM objects (like SQLAlchemy models) using attribute access instead of dictionary access. You need it when converting SQLAlchemy objects to Pydantic models.


class PostOut(BaseModel):
    Posts: Post
    votes: int

    class Config:
        from_attributes = True


#The schema for creating the user
class UserCreate(BaseModel):
    email: EmailStr
    password: str


#login schema
class UserLogin(BaseModel):
    email: EmailStr
    password: str


#token schema
class Token(BaseModel):
    access_token: str
    token_type: str


#schema for token data
class TokenData(BaseModel):
    id: Optional[str] = None


class Vote(BaseModel):
    post_id: int
    # dir: conint(le=1)
    #dir: Annotated[int, Field(ge=0, le=1)] 1 way to include that 0 or 1 constraint
    dir: Literal[0, 1] #another way to include that 0 or 1 constraint