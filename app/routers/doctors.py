from fastapi import APIRouter, Request, Depends, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from slowapi import Limiter
from main import limiter
from app.security import verify_password

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# doctor login
@router.get("/login", response_class=HTMLResponse)
@router.limit("10/minute")
async def doctor_login_get(request: Request):
    return templates.TemplateResponse("04_doctor_login.html", {"request": request})

@router.post("/login", response_class=HTMLResponse)
@router.limit("10/minute")
async def doctor_login_post(request: Request, doctor_id:int = Form(...), password: str = Form(...), phone_number:str = Form(...)):
    if verify_password(password, doctor_id, request=request):
        response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
        return response
    else:
        return templates.TemplateResponse("04_doctor_login.html", {"request": request, "error": "Invalid doctor ID or password"},
            status_code=status.HTTP_401_UNAUTHORIZED)

# doctor dashboard
@router.get("/dashboard", response_class=HTMLResponse)
@router.limit("10/minute")
async def doctor_dashboard(request: Request):
    return templates.TemplateResponse("", {"request":request})