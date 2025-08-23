from fastapi.templating import Jinja2Templates
from fastapi import APIRouter, Request, Form, status, Path, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from utils.limiter import limiter
from sqlalchemy.orm import Session
from database import get_db
from security import verify_password

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# display doctor login
@router.get("doctor/login", response_class=HTMLResponse)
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
        return templates.TemplateResponse("patient_login.html", {"request": request, "error": "Invalid patient ID"}, status_code=400)
    if verify_password(doctor_id_int, password, request, db):
        return RedirectResponse(url=f"/doctor/{doctor_id}/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    else:
        return templates.TemplateResponse("doctor_login.html", {"request": request, "error": "Invalid patient ID or password"},
            status_code=401)

# display doctor dashboard
@router.get("/doctor/{doctor_id}/dashboard", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def doctor_dashboard(request: Request, doctor_id: str = Path(...)):
    return templates.TemplateResponse("doctor_dashboard.html", {"request":request, "doctor_id":doctor_id})