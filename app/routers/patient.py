from fastapi.templating import Jinja2Templates
from fastapi import APIRouter, Request, Form, status, Path, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from utils.limiter import limiter
from sqlalchemy.orm import Session
from database import get_db
from security import verify_password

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
async def patient_dashboard(request: Request, patient_id:str = Path(...)):
    return templates.TemplateResponse("patient_dashboard.html", {"request":request, "patient_id":patient_id})