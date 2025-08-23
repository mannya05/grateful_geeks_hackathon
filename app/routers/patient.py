from fastapi.templating import Jinja2Templates
from fastapi import APIRouter, Request, Form, status, Path, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from utils.limiter import limiter
from sqlalchemy.orm import Session
from database import get_db
from security import verify_password
from models import Patient, Doctor, NursePatientMap, Nurse

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# display patient login
@router.get("/patient/login", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def patient_login_get(request: Request):
    return templates.TemplateResponse("patient_login.html", {"request": request, "error":None})

# redirect patient to his dashboard
@router.post("/patient/login", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def patient_login_post(request: Request, patient_id:str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    try:
        patient_id_int = int(patient_id)
    except ValueError:
        return templates.TemplateResponse("patient_login.html", {"request": request, "error": "Invalid patient ID"}, status_code=400)
    if verify_password(patient_id_int, password, request, db):
        return RedirectResponse(url=f"/patient/{patient_id}/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    else:
        return templates.TemplateResponse("patient_login.html", {"request": request, "error": "Invalid patient ID or password"},
            status_code=401)

# display patient dashboard
@router.get("/patient/{patient_id}/dashboard", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def patient_dashboard(request: Request, patient_id:int = Path(...), db:Session = Depends(get_db)):
    patient_data = db.query(Patient).filter(Patient.patient_id==patient_id).first()
    if not patient_data:
        return templates.TemplateResponse("error_page.html", {"request": request, "message": "Patient not found"})
    
    doctor = db.query(Doctor).filter(Doctor.doctor_id==patient_data.prim_doctor_id).first()
    if doctor:
        doctor_name=f"Dr. {doctor.first_name}"
        department = doctor.department
    else:
        doctor_name = "Unavailable"
        department = "Unavailable"
        
    nurse_links = db.query(NursePatientMap).filter(NursePatientMap.patient_id == patient_id).all()
    nurses = []
    for link in nurse_links:
        nurse = db.query(Nurse).filter(Nurse.nurse_id == link.nurse_id).first()
        if nurse:
            nurses.append({
                "nurse_name": f"{nurse.first_name} {nurse.last_name}",
                "department": nurse.department or "Unavailable"
            })

    
    patient_name = f"{patient_data.first_name} {patient_data.last_name}"
    routine_list = patient_data.my_routine or []
    meds = {"MORNING": None, "EVENING": None}
    for routine in routine_list:
        if not meds["MORNING"] and routine.get("morning_med"):
            meds["MORNING"] = routine["morning_med"]
        if not meds["EVENING"] and routine.get("evening_med"):
            meds["EVENING"] = routine["evening_med"]

    slots = []
    if meds["MORNING"]:
        slots.append({"label": "MORNING", "med_name": meds["MORNING"]})
    if meds["EVENING"]:
        slots.append({"label": "EVENING", "med_name": meds["EVENING"]})


    return templates.TemplateResponse("patient_dashboard.html", {
        "request":request,
        "patient_name":patient_name,
        "slots":slots,
        "doctor_name":doctor_name,
        "department":department,
        "nurses":nurses
    })