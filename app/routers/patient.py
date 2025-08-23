from fastapi import APIRouter, Request, Form, status, Path
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from utils.limiter import limiter
from security import verify_password

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# show empty patient login page
@router.get("/login", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def patient_login_get(request: Request):
    return templates.TemplateResponse("03_patient_login.html", {"request": request, "error":None})

# redirect user to his dashboard
@router.post("/login", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def patient_login_post(request: Request, patient_id:str = Form(...), password: str = Form(...), phone_number:str = Form(...)):
    try:
        patient_id_int = int(patient_id)
    except ValueError:
        return {"error": "Invalid patient ID"}
    if verify_password(password, patient_id_int, request=request):
        response = RedirectResponse(url=f"patients/{patient_id}/dashboard", status_code=status.HTTP_303_SEE_OTHER)
        return response
    else:
        return templates.TemplateResponse("03_patient_login.html", {"request": request, "error": "Invalid patient ID or password"},
            status_code=status.HTTP_401_UNAUTHORIZED)

# patient dashboard
@router.get("/{patient_id}/dashboard", response_class=HTMLResponse)
@limiter.limit("10/minute")
async def patient_dashboard(request: Request, patient_id:int = Path(...)):
    return templates.TemplateResponse("08_patient_dashboard.html", {"request":request, "patient_id":patient_id})