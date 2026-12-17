"""Builds the HTML report and sends it through Gmail SMTP."""
import re
import smtplib
import ssl
from email.message import EmailMessage
from html import escape
from pathlib import Path
from string import Template
import config

TEMPLATE = Path(__file__).parent / "email_templates" / "report.html"


def valid_email(address: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", address or ""))


def build_html(data: dict) -> str:
    c, a, steps = data["current"], data["air"], data["forecast"]["next_24h"]
    facts = {"Feels like": f"{c['feels_like']} °C", "Humidity": f"{c['humidity']}%",
             "Wind": f"{c['wind_kmh']} km/h",
             "AQI (1-5)": f"{a['aqi'] or 'N/A'} ({a['category']})",
             "Rain probability (forecast, 24 h peak)": f"{max(s['rain_pct'] for s in steps)}%"}
    fact_rows = "".join(f"<tr><td>{k}</td><td><b>{escape(v)}</b></td></tr>" for k, v in facts.items())
    rows = "".join(
        f"<tr><td>{escape(s['time'])}</td><td><img src='https://openweathermap.org/img/wn/{s['icon']}.png' "
        f"width='30' alt=''>{escape(s['condition'])}</td><td>{s['temp']} °C</td><td>{s['rain_pct']}%</td></tr>"
        for s in steps)
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        city=escape(f"{c['city']}, {c['country']}"), observed=escape(c["observed"]),
        icon=escape(c["icon"]), condition=escape(c["condition"]), temp=c["temp"],
        facts=fact_rows, rows=rows, source=escape(data["source"]),
        summary=escape(data["summary"]).replace("\n", "<br>"))


def send_email(recipient: str, subject: str, html: str) -> None:
    """Raises ValueError with a readable message on failure."""
    if not valid_email(recipient):
        raise ValueError("Invalid email address.")
    sender = config.require("GMAIL_ADDRESS")
    password = config.require("GMAIL_APP_PASSWORD").replace(" ", "")
    msg = EmailMessage()
    msg["From"], msg["To"] = sender, recipient
    msg["Subject"] = subject.replace("\n", " ")
    msg.set_content("Open this message in an HTML-capable email app.")
    msg.add_alternative(html, subtype="html")
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=20) as s:
            s.login(sender, password)
            s.send_message(msg)
    except smtplib.SMTPAuthenticationError:
        raise ValueError("Gmail login failed. Check the address and App Password.") from None
    except (smtplib.SMTPException, OSError):
        raise ValueError("Could not send the email. Check the network and try again.") from None
