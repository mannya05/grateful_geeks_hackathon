import random
import smtplib
import bcrypt
from fastapi import HTTPException, Request, Depends
from sqlalchemy.orm import Session
from models import Patient, Doctor, Appointment
from database import get_db

# helper functions
def verify_password(user_id: int, plain_password: str, request: Request, db: Session)->bool:
    path = request.url.path
    if path.startswith('/patient/login'):
        hashed_password = db.query(Patient.hash_password).filter(Patient.patient_id==user_id).scalar()
    else:
        hashed_password = db.query(Doctor.hash_password).filter(Doctor.doctor_id==user_id).scalar()
    
    if not hashed_password:
        return False
    if isinstance(hashed_password, str):
        hashed_password = hashed_password.encode('utf-8')
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password)
        
def hash_password(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt)