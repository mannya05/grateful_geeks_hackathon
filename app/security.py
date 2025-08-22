import random
import smtplib
from fastapi import HTTPException


def generate_otp():
    """Generates a 6 digit OTP"""
    return str(random.randint(100000, 999999))

def verify_password(plain_password, hashed_password):
    pass

def send_otp_via_email(to, body):
    """Send the OTP to a mobile number using twilio"""
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = "nj323875@gmail.com"
    receiver_email = to
    content = ""
    app_password = ""  # this password has been revoked, generate new on https://myaccount.google.com/apppasswords

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Upgrade to secure connection
        server.login(sender_email, app_password)
        server.sendmail(sender_email, receiver_email, content)
    except Exception as e:
        print(f"Failed to send email: {e}")
    finally:
        server.quit()