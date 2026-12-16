# NSSF Navigator - Starter (Tech Lead / Backend)

Sample clinics in `clinics_sample.csv` are MADE-UP for practice. Replace them with the real ODC data.

## Setup (once)
1. Install Python 3.10+ and VS Code.
2. Open this folder in VS Code, open the Terminal.
3. Create a private Python box:
   - Windows:  python -m venv venv   then   venv\Scripts\activate
   - Mac/Linux: python3 -m venv venv  then   source venv/bin/activate
4. Install the tools:  pip install -r requirements.txt
5. Load the clinics:   python database.py

## Run the API
    uvicorn main:app --reload
Open http://127.0.0.1:8000/docs in your browser, click POST /help, "Try it out".
Example body:
    {"message": "fell from motorbike on the way to work", "lat": 11.5564, "lon": 104.9282}

## Run the Telegram bot
1. In Telegram, chat with @BotFather, send /newbot, follow the steps, copy the token.
2. Copy .env.example to .env and paste the token after TELEGRAM_TOKEN=
3. Keep the API running, open a SECOND terminal (activate venv again), run:  python bot.py
4. Open your bot in Telegram and send /start.

## Turn on the AI (optional, do this last)
1. Create an account at https://platform.claude.com/ and make an API key (check pricing there first).
2. Paste the key after ANTHROPIC_API_KEY= in your .env file.
3. Restart the API. Test with:  python test_llm.py
Without a key the app still works using the keyword backup rules.

## Files
- database.py : CSV -> SQLite database (Step 3)
- logic.py    : distance search + backup rules + safety (Steps 4 and 6)
- llm.py      : the AI part: reads the message, fills the form (Step 6)
- test_llm.py : compare AI answers with the backup rules
- main.py     : API doors /triage, /clinics/nearby, /help (Step 5)
- bot.py      : Telegram bot (Step 7)
