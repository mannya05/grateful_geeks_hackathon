import random
import smtplib
from fastapi import HTTPException, Request
import bcrypt
from sqlalchemy.orm import Session
from app.models import Patient, Doctor, Appointment
from app.database import SessionLocal

# helper functions
def generate_otp():
    """Generates a 6 digit OTP"""
    return str(random.randint(100000, 999999))

def verify_password(plain_password: str, user_id: int, request: Request):
    session = SessionLocal()
    try:
        path = request.url.path
        if path.startswith('/patient/login'):
            hashed_password = session.query(Patient.hash_password).filter(Patient.patient_id==user_id).scalar()
        else:
            hashed_password = session.query(Doctor.hash_password).filter(Doctor.doctor_id==1).scalar()
        
        if not hashed_password:
            return False
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password)
    finally:
        session.close()
    
def send_login_otp_via_email(to):
    """Send the OTP to a mobile number using twilio"""
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = "nj323875@gmail.com"
    receiver_email = to
    content = f"{generate_otp()} is your otp to login to your account"
    app_password = "mwsq dpru gswa tcsa"  # this password has been revoked, generate new on https://myaccount.google.com/apppasswords

def send_signup_otp_via_email(to):
    """Send the OTP to a mobile number using twilio"""
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = "nj323875@gmail.com"
    receiver_email = to
    content = f"{generate_otp()} is your otp to signup to your account"
    app_password = "mwsq dpru gswa tcsa"  # this password has been revoked, generate new on https://myaccount.google.com/apppasswords

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Upgrade to secure connection
        server.login(sender_email, app_password)
        server.sendmail(sender_email, receiver_email, content)
    except Exception as e:
        print(f"Failed to send email: {e}")
    finally:
        server.quit()
        
def hash_password(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt)

# it extracts the salt from hashed password and applies it on plain password to check if it makes the same password
def check_password(plain_password, hash_password):
    return bcrypt.checkpw(plain_password.encode("utf-8"), hash_password)