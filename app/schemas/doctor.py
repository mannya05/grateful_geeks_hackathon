from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date


class DoctorBase(BaseModel):
    first_name: str
    last_name: str
    dob: Optional[date]
    gender: str
    phone_num: Optional[str]
    email: Optional[EmailStr]
    hash_password: str
    department: str
    qualification: str
    consultation_fee: float
    availability_status: Optional[str] = "Available"
    
class DoctorCreate(DoctorBase):
    pass

class DoctorUpdate(BaseModel):
    first_name: Optional[str]
    last_name: Optional[str]
    department: Optional[str]
    availability_status: Optional[str]

class DoctorResponse(DoctorBase):
    doctor_id: int

    class Config:
        orm_mode = True