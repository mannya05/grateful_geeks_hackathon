from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date

class PatientBase(BaseModel):
    first_name: str
    last_name: str
    dob: date
    gender: str
    phone_num: Optional[str]
    email: Optional[EmailStr]
    hash_password: str
    address: str
    blood_group: Optional[str]
    allergies: Optional[str]

class PatientCreate(PatientBase):
    prim_doctor_id: Optional[int]

class PatientResponse(PatientBase):
    patient_id: int
    prim_doctor_id: Optional[int]

    class Config:
        orm_mode = True     # It will correctly convert it to a Pydantic model that FastAPI can return as JSON.
