from fastapi import APIRouter, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from slowapi import Limiter
from main import limiter
from app.security import verify_password

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# show empty patient login page
@router.get("/login", response_class=HTMLResponse)
@router.limit("10/minute")
async def patient_login_get(request: Request):
    return templates.TemplateResponse("03_patient_login.html", {"request": request, "error":None})

@router.post("/login", response_class=HTMLResponse)
@router.limit("10/minute")
async def patient_login_post(request: Request, patient_id:int = Form(...), password: str = Form(...), phone_number:str = Form(...)):
    if verify_password(password, patient_id, request=request):
        response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
        return response
    else:
        return templates.TemplateResponse("03_patient_login.html", {"request": request, "error": "Invalid patient ID or password"},
            status_code=status.HTTP_401_UNAUTHORIZED)

# patient dashboard
@router.get("/dashboard", response_class=HTMLResponse)
@router.limit("10/minute")
async def patient_dashboard(request: Request):
    return templates.TemplateResponse("", {"request":request})