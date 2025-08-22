from pydantic import BaseModel, EmailStr, constr
from datetime import date, datetime
from typing import Optional

class NurseBase(BaseModel):
    first_name: str
    last_name: str
    phone_num: Optional[str] = None
    email: Optional[EmailStr] = None
    department: str
    qualification: str
    shift: str

class NurseCreate(NurseBase):
    pass

class NurseUpdate(BaseModel):
    shift: Optional[str] = None

class NurseResponse(NurseBase):
    nurse_id: int

    class Config:
        orm_mode = True