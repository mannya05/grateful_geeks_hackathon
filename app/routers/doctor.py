from fastapi.templating import Jinja2Templates
from fastapi import APIRouter, Request, Form, status, Path, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from utils.limiter import limiter
from sqlalchemy.orm import Session
from database import get_db
from security import verify_password
from models import Doctor, Patient
from datetime import date

def compute_age(dob: date):
    today = date.today()
    age = today.year - dob.year
    # If birthday has not occurred yet this year, subtract 1
    if (today.month, today.day) < (dob.month, dob.day):
        age -= 1
    return age

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# display doctor login
@router.get("/doctor/login", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def doctor_login_get(request: Request):
    return templates.TemplateResponse("doctor_login.html", {"request": request,"error":None})

# redirect doctor to his dashboard
@router.post("/doctor/login", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def doctor_login_post(request: Request, doctor_id:int = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    try:
        doctor_id_int = int(doctor_id)
    except ValueError:
        return templates.TemplateResponse("doctor_login.html", {"request": request, "error": "Invalid doctor ID"}, status_code=400)
    if verify_password(doctor_id_int, password, request, db):
        return RedirectResponse(url=f"/doctor/{doctor_id}/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    else:
        return templates.TemplateResponse("doctor_login.html", {"request": request, "error": "Invalid doctor ID or password"},
            status_code=401)

# display doctor dashboard
@router.get("/doctor/{doctor_id}/dashboard", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def doctor_dashboard(request: Request, doctor_id:int = Path(...), db:Session = Depends(get_db)):
    doctor_data = db.query(Doctor).filter(Doctor.doctor_id==doctor_id).first()
    if not doctor_data:
        return templates.TemplateResponse("error_page.html", {"request": request, "message": "Doctor not found"})
    print("Doctor ID in dashboard:", doctor_id)

    # get patients
    patients = db.query(Patient).filter(Patient.prim_doctor_id==doctor_id).all()
    patient_info = [(f"{p.first_name} {p.last_name}", compute_age(p.dob)) for p in patients]

    return templates.TemplateResponse("doctor_dashboard.html", {
        "request":request, 
        "doctor_name":doctor_data.first_name + " " + doctor_data.last_name, 
        "patient_info":patient_info
    })