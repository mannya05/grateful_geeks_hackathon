from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from routers import doctor, patient, bot_with_lang
from utils.limiter import limiter
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from googletrans import Translator
from pydantic import BaseModel


# setup app
app = FastAPI(title="CareSync")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory='templates')
app.state.limiter = limiter

# include routers
app.include_router(patient.router, tags=['patients'])
app.include_router(doctor.router, tags=['doctors'])
app.include_router(bot_with_lang.router, tags=['bot_with_lang'])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

patients = pd.read_csv("/services/patient_israel.csv")

# Translator
translator = Translator()

# Safe translation wrapper
def safe_translate(text, lang="en"):
    try:
        return translator.translate(text, dest=lang).text
    except Exception as e:
        print(f"[Translation Error] {e}")  # log in terminal
        return text  # fallback to English

# Request body structure
class ChatRequest(BaseModel):
    message: str
    lang: str
    last_msg_type: str | None = None
    patient_id: str | None = None

# Utility: emergency response
def emergency_response(lang="en"):
    text = "🚨 Emergency detected! Please call the emergency helpline (108) or contact your doctor immediately."
    return safe_translate(text, lang)

# Utility: appointment info
def get_full_appointment_info(patient, lang="en"):
    text = (
        f"🗓️ Next Appointment: {patient['next_appointment']} with Dr. {patient['doctor_name']}\n"
        f"📌 Appointment Status: {patient['appointment_status']}\n"
        f"📝 Doctor's Notes: {patient['notes']}"
    )
    return safe_translate(text, lang)

# Endpoint: chatbot
@app.post("/help", response_class=HTMLResponse)
def chat(req: ChatRequest):
    print("📩 Raw request:", dict(req))
    user_input = req.message.lower().strip()
    lang = req.lang
    last_msg_type = req.last_msg_type
    patient = None

    # If patient ID provided, lookup in CSV
    # If patient ID provided, lookup in CSV
    
    if req.patient_id:
        pid = req.patient_id.strip().lower()
        print("searching for:",pid)

    # Try match by numeric id
        if pid.isdigit():
            pid = int(pid)
            pdata = patients[patients["patient_id"] == pid]
            if not pdata.empty:
                patient = pdata.iloc[0]
        else:
        # Try match by full name
            parts = pid.split()
            if len(parts) >= 2:
                pdata = patients[
                (patients["first_name"].str.lower() == parts[0]) &
                (patients["last_name"].str.lower() == parts[1])
                ]
                if not pdata.empty:
                    patient = pdata.iloc[0]        

    # Exit
    if user_input in ["exit", "quit"]:
        return {"reply": safe_translate("Bye! Take care! 👋", lang), "last_msg_type": None}

    # Emergency
    if "emergency" in user_input:
        return {"reply": emergency_response(lang), "last_msg_type": None}

    # After appointment info
    if last_msg_type == "appointment_info" and user_input in ["ok", "thanks", "thank you", "fine", "okay"]:
        return {
            "reply": safe_translate("Glad to help! Is there anything else I can assist you with?", lang),
            "last_msg_type": "waiting_help_query"
        }

    # If user says "no" after further help query
    if last_msg_type == "waiting_help_query" and user_input in ["no", "nah", "not now"]:
        return {"reply": safe_translate("Bye! Take care! 👋", lang), "last_msg_type": None}

    # If patient found, show appointment info
    if patient is not None:
        return {"reply": get_full_appointment_info(patient, lang), "last_msg_type": "appointment_info"}

    # Default
    return {
        "reply": safe_translate(
            "🤖 I can only help with emergencies now. Type 'emergency' if needed or 'exit' to leave.",
            lang
        ),
        "last_msg_type": last_msg_type
    }
