import pandas as pd
from googletrans import Translator
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# Load patient dataset
patients = pd.read_csv("patient_israel.csv")
# print(patients.head())
# # patients["patient_id"] = patients["patient_id"].astype(int)
# print("✅ Loaded patient IDs:", patients["patient_id"].tolist()[:20])
# print("✅ First few names:", patients[["first_name","last_name"]].head())

# Translator
translator = Translator()

# Safe translation wrapper
def safe_translate(text, lang="en"):
    try:
        return translator.translate(text, dest=lang).text
    except Exception as e:
        print(f"[Translation Error] {e}")  # log in terminal
        return text  # fallback to English

# FastAPI app
app = FastAPI()

origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500"
]


# Allow CORS (frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
@app.post("/chat")
def chat(req: ChatRequest):
    print("📩 Raw request:", req.dict())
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
