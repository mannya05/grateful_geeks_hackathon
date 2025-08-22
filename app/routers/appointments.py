from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# router = APIRouter()
# templates = Jinja2Templates(directory="templates")

# # doctor login
# @router.get("/doctor_login", response_class=HTMLResponse)
# async def main_home(request: Request):
#     return templates.TemplateResponse("03_patient_login.html", {"request": request})