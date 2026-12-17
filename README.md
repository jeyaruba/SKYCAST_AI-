# SKYCAST AI
Intelligent weather prediction and email automation. "Prediction" means OpenWeather's forecast; the AI explains it and trains no model of its own.

## Run locally (VS Code, Python 3.11+)
1. Open this folder, then open a terminal.
2. `python -m venv .venv`
3. Activate: `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS/Linux)
4. `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and fill it in.
6. `streamlit run app.py`
7. Tests: `python -m pytest`

## Keys
- OpenWeather: sign up at openweathermap.org, open "API keys". New keys can take a while to activate. The free current, forecast and air pollution APIs are used.
- Groq: create a key at console.groq.com/keys. If a model is retired, change `GROQ_MODEL`.
- Gmail: turn on 2-Step Verification, then create an App Password at myaccount.google.com/apppasswords. Do not use your normal password.

## Deploy on Streamlit Community Cloud
1. Push the folder contents to a GitHub repository (`.env` is ignored).
2. At share.streamlit.io create an app with main file `app.py`; pick Python 3.11+ in advanced settings.
3. Paste secrets in TOML form, for example `OPENWEATHER_API_KEY = "..."` (same names as `.env.example`).
4. Set `APP_PASSWORD` so strangers cannot send mail from your account.

## Scheduled email
Streamlit Cloud sleeps and cannot run an always-on scheduler.

**GitHub Actions (cloud):** add repository Secrets with the names used in `.github/workflows/daily-report.yml`. Edit the `cron` line (UTC) to change the time. Test with "Run workflow". Runs can be delayed, and GitHub may disable schedules in inactive public repositories. The app's "Save daily schedule" button does not change this workflow.

**Your computer or an always-on server:** save a schedule on the Email page (or set the `REPORT_*` values), then run `python scheduler.py`. The time is the machine's local time, and the machine must stay on. One schedule is stored.

## Limits
AI text can be wrong; check official warnings before travelling. Travel advice uses weather only, not traffic or road data.
