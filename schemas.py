from pydantic import BaseModel

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str

class UserOut(UserCreate):
    id: int
    class Config:
        orm_mode = True