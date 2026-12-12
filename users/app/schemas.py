from pydantic import BaseModel, EmailStr

class UserIn(BaseModel):
    email: EmailStr
    full_name: str

class UserOut(UserIn):
    pass
