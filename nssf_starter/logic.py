"""STEPS 4 and 6: the main brain (distance search + understanding the message)."""
from math import radians, sin, cos, asin, sqrt

from llm import llm_triage  # the AI part lives in llm.py

EMERGENCY_NUMBERS = "Ambulance 119 | Police 117 | Fire 118"
DISCLAIMER = "Note: This is not a medical diagnosis. It only helps you find a covered clinic."

EMERGENCY_WORDS = ["can't breathe", "cannot breathe", "unconscious", "bleeding a lot",
                   "ដកដង្ហើមមិនកើត", "សន្លប់", "ឈាមច្រើន"]
WORK_WORDS = ["work", "factory", "on the way", "motorbike", "accident",
              "ធ្វើការ", "រោងចក្រ", "ដួល"]
SPELLING_FIXES = {"fevr": "fever", "feva": "fever"}


# ---------- STEP 4: distance ----------
def distance_km(lat1, lon1, lat2, lon2):
    """Straight-line distance between two GPS points (Haversine formula)."""
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(a))


def nearest_clinics(conn, lat, lon, scheme, limit=3):
    rows = conn.execute("SELECT * FROM clinics WHERE scheme = ?", (scheme,)).fetchall()
    results = []
    for r in rows:
        d = distance_km(lat, lon, r["lat"], r["lon"])
        results.append({"name": r["name"], "type": r["type"], "phone": r["phone"],
                        "distance_km": round(d, 2),
                        "maps_link": f"https://www.google.com/maps/search/?api=1&query={r['lat']},{r['lon']}"})
    results.sort(key=lambda c: c["distance_km"])
    return results[:limit]


# ---------- STEP 6: understand the message ----------
def clean_text(message):
    text = " ".join(message.lower().split())
    for wrong, right in SPELLING_FIXES.items():
        text = text.replace(wrong, right)
    return text


def keyword_triage(message):
    text = clean_text(message)
    form = {"urgency": "normal", "scheme": "general"}
    if any(w in text for w in EMERGENCY_WORDS):
        form["urgency"] = "emergency"
    if any(w in text for w in WORK_WORDS):
        form["scheme"] = "occupational"
        if form["urgency"] == "normal":
            form["urgency"] = "urgent"
    return form


def triage(message):
    form = llm_triage(message)
    # Safety: if the AI failed or gave a strange answer, use the backup rules.
    if not form or form.get("scheme") not in ("general", "occupational") \
            or form.get("urgency") not in ("normal", "urgent", "emergency"):
        form = keyword_triage(message)
    # Safety: emergency words ALWAYS win, even if the AI missed them.
    if keyword_triage(message)["urgency"] == "emergency":
        form["urgency"] = "emergency"
    return form
