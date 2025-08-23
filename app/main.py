from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from routers import doctor, patient, appointment
from utils.limiter import limiter

# setup app
app = FastAPI(title="CareSync")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory='templates')
app.state.limiter = limiter

# include routers
app.include_router(patient.router, tags=['patients'])
app.include_router(doctor.router, tags=['doctors'])
# app.include_router(appointment.router, tags=['appointments'])

# common endpoints
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("home_page.html", {"request": request})

@app.get("/main_home_page", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("main_home_page.html", {"request": request})

@app.get("/signup_page", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("signup_page.html", {"request": request})

@app.get("/notification", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("notification.html", {"request": request})

@app.get("/about_us", response_class=HTMLResponse)
async def main_home(request: Request):
    return templates.TemplateResponse("about_us.html", {"request": request})