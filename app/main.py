from fastapi import FastAPI, Query, Path, Request, HTTPException, Form
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from routers import doctors, patients
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import json

# setup app
app = FastAPI(title="CareSync")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory='templates')

# setup limiter
limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter

# include routers
app.include_router(patients.router, prefix="/patients", tags=['patients'])
app.include_router(doctors.router, prefix="/doctors", tags=['doctors'])
# app.include_router(appointments.router, prefix="/appointments", tags=['appointments'])

# common endpoints
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("01_home_page.html", {"request": request})

@app.get("/main_home_page", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("02_main_home_page.html", {"request": request})

@app.get("/signup_page", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("05_signup_page.html", {"request": request})

@app.get("/notification", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("06_notification.html", {"request": request})

@app.get("/about_us", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("07_about_us.html", {"request": request})