from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# doctor login
@router.get("/login", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("04_doctor_login.html", {"request": request})

# doctor dashboard
@router.get("/dashboard", response_class=HTMLResponse)
async def doctor_dashboard(request: Request):
    return templates.TemplateResponse("", {"request":request})