"""STEP 5: The API "doors" that the Telegram bot (and others) call."""
from fastapi import FastAPI
from pydantic import BaseModel

from database import get_conn
from logic import (triage, nearest_clinics, EMERGENCY_NUMBERS, DISCLAIMER)

app = FastAPI(title="NSSF Navigator API")


class HelpRequest(BaseModel):
    message: str
    lat: float
    lon: float


@app.get("/")
def home():
    return {"status": "API is running"}


@app.post("/triage")
def triage_door(req: dict):
    """Door 1: message in, form out (urgency + scheme)."""
    return triage(req.get("message", ""))


@app.get("/clinics/nearby")
def nearby_door(lat: float, lon: float, scheme: str = "general", limit: int = 3):
    """Door 2: GPS + scheme in, closest clinics out."""
    conn = get_conn()
    clinics = nearest_clinics(conn, lat, lon, scheme, limit)
    conn.close()
    return {"clinics": clinics}


@app.post("/help")
def help_door(req: HelpRequest):
    """Door 3 (the bot uses this one): does everything in one call."""
    form = triage(req.message)
    if form["urgency"] == "emergency":
        return {"emergency": True, "numbers": EMERGENCY_NUMBERS,
                "advice": "Call emergency services NOW or go to the nearest hospital.",
                "disclaimer": DISCLAIMER}
    conn = get_conn()
    clinics = nearest_clinics(conn, req.lat, req.lon, form["scheme"])
    conn.close()
    documents = ["NSSF card", "National ID"]
    if form["scheme"] == "occupational":
        documents.append("Referral note from factory")
    return {"emergency": False, "scheme": form["scheme"], "urgency": form["urgency"],
            "documents": documents, "clinics": clinics, "disclaimer": DISCLAIMER}
