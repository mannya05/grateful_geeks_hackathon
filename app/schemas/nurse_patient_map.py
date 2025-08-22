from pydantic import BaseModel, EmailStr, constr
from datetime import date, datetime
from typing import Optional

class NursePatientMapBase(BaseModel):
    nurse_id: int
    patient_id: int
    shift: str
    start_date: Optional[date] = date.today()
    end_date: Optional[date] = None

class NursePatientMapCreate(NursePatientMapBase):
    pass

class NursePatientMapUpdate(BaseModel):
    end_date: Optional[date] = None

class NursePatientMapResponse(NursePatientMapBase):
    map_id: int

    class Config:
        orm_mode = True