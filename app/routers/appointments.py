from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# all appointments page? needed?
@router.get("/all", response_class=HTMLResponse)
async def all_appointments_page(request: Request):
    return templates.TemplateResponse("06_notification.html", {"request":request})