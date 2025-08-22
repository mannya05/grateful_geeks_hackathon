from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# patient login
@router.get("/login", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("03_patient_login.html", {"request": request})

# patient dashboard
@router.get("/dashboard", response_class=HTMLResponse)
async def patient_dashboard(request: Request):
    return templates.TemplateResponse("", {"request":request})