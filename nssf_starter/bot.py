"""STEP 7: Telegram bot. It asks for location, then sends messages to the API."""
import os
import requests
from dotenv import load_dotenv
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
TOKEN = os.getenv("TELEGRAM_TOKEN")


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    button = KeyboardButton("📍 Share my location", request_location=True)
    await update.message.reply_text(
        "Hello! Please share your location so I can find clinics near you.",
        reply_markup=ReplyKeyboardMarkup([[button]], resize_keyboard=True),
    )


async def got_location(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    loc = update.message.location
    ctx.user_data["loc"] = (loc.latitude, loc.longitude)
    await update.message.reply_text("Thank you! Now type or say what happened (Khmer or English).")


async def got_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if "loc" not in ctx.user_data:
        await update.message.reply_text("Please tap /start and share your location first.")
        return
    lat, lon = ctx.user_data["loc"]
    try:
        r = requests.post(f"{API_URL}/help", timeout=20,
                          json={"message": update.message.text, "lat": lat, "lon": lon}).json()
    except Exception:
        await update.message.reply_text("Sorry, the service is busy. If urgent, call 119.")
        return

    if r["emergency"]:
        text = f"🚨 CALL NOW\n{r['numbers']}\n{r['advice']}\n\n{r['disclaimer']}"
    else:
        lines = [f"Scheme: {r['scheme']}", "Closest covered clinics:"]
        for i, c in enumerate(r["clinics"], 1):
            lines.append(f"{i}. {c['name']} ({c['distance_km']} km)\n   Tel: {c['phone']}\n   {c['maps_link']}")
        lines.append("Bring: " + ", ".join(r["documents"]))
        lines.append(r["disclaimer"])
        text = "\n".join(lines)
    await update.message.reply_text(text)


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.LOCATION, got_location))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, got_text))
    app.run_polling()


if __name__ == "__main__":
    main()
