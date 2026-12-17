import json
from datetime import datetime, time
from html import escape
import streamlit as st
import config
import scheduler
from components.ui import cards, chart, load_css
from email_service import build_html, send_email, valid_email
from weather_service import WeatherError

st.set_page_config(page_title="SkyCast AI", page_icon="🌦️", layout="wide")
load_css()
st.sidebar.title("SkyCast AI")
page = st.sidebar.radio("Go to", ["Dashboard", "Forecast", "Air quality", "AI analysis", "Email"])
with st.sidebar.form("search"):
    city = st.text_input("City", "Coimbatore", max_chars=80)
    searched = st.form_submit_button("Get weather")

if searched or "data" not in st.session_state:
    try:
        with st.spinner("Loading weather…"):
            st.session_state.data = scheduler.build_report(city)
    except (WeatherError, ValueError) as error:
        st.error(str(error))
        st.session_state.pop("data", None)
        st.stop()

data = st.session_state.data
c, f, a = data["current"], data["forecast"], data["air"]
st.title(f"{c['city']}, {c['country']}")
st.caption(f"Observed {c['observed']} (city local time)")

if page == "Dashboard":
    st.markdown(f"<div class='hero'><img src='https://openweathermap.org/img/wn/{escape(c['icon'])}@4x.png' alt=''>"
                f"<strong>{c['temp']}°C</strong><h3>{escape(c['condition'])}</h3></div>", unsafe_allow_html=True)
    visibility = f"{c['visibility_km']} km" if c["visibility_km"] is not None else "N/A"
    cards({"Feels like": f"{c['feels_like']}°C", "Humidity": f"{c['humidity']}%",
           "Wind": f"{c['wind_kmh']} km/h", "Pressure": f"{c['pressure']} hPa",
           "Visibility": visibility, "Sunrise": c["sunrise"], "Sunset": c["sunset"],
           "Air quality": a["category"]})
elif page == "Forecast":
    st.subheader("Next 24 hours (forecast)")
    day = f["next_24h"]
    x = [s["time"] for s in day]
    chart(x, [s["temp"] for s in day], "Temperature (°C)")
    chart(x, [s["rain_pct"] for s in day], "Rain probability (%)", "bar")
    st.dataframe([{k: s[k] for k in ("time", "condition", "temp", "rain_pct")} for s in day],
                 width="stretch", hide_index=True)
    st.subheader("5-day forecast")
    st.caption("Built from 3-hour steps, so the first day can be partial.")
    st.dataframe(f["daily"], width="stretch", hide_index=True)
    chart([s["time"] for s in f["steps"]], [s["temp"] for s in f["steps"]], "Temperature trend (°C)")
elif page == "Air quality":
    cards({"AQI (1 good, 5 very poor)": a["aqi"] or "N/A", "Category": a["category"],
           "PM2.5 µg/m³": a["pm2_5"] if a["pm2_5"] is not None else "N/A",
           "PM10 µg/m³": a["pm10"] if a["pm10"] is not None else "N/A"})
    st.info(a["advice"])
elif page == "AI analysis":
    st.caption(f"Source: {data['source']}")
    st.markdown(data["summary"].replace("\n", "  \n"))
else:
    html = build_html(data)
    recipient = st.text_input("Recipient email").strip()
    password = config.get("APP_PASSWORD")
    allowed = not password or st.text_input("App password", type="password") == password
    left, right = st.columns(2)
    test = left.button("Send test email")
    send = right.button("Send report now")
    if test or send:
        if not allowed:
            st.error("Wrong app password.")
        else:
            try:
                body = "<h2>SkyCast AI test email</h2><p>Gmail is set up.</p>" if test else html
                send_email(recipient, "SkyCast AI test" if test else f"SkyCast briefing: {c['city']}", body)
                st.success("Email sent.")
            except ValueError as error:
                st.error(str(error))
    st.subheader("Daily delivery")
    when = st.time_input("Delivery time", time(7, 0))
    if st.button("Save daily schedule"):
        if not allowed:
            st.error("Wrong app password.")
        elif not valid_email(recipient):
            st.error("Enter a valid recipient email.")
        else:
            job = {"city": f"{c['city']},{c['country']}", "recipient": recipient, "time": when.strftime("%H:%M")}
            scheduler.SCHEDULE.write_text(json.dumps(job))
            st.success("Saved. It runs only while `python scheduler.py` is running on the same computer.")
    utc = datetime.combine(datetime.today(), when).astimezone().utctimetuple()
    st.caption(f"GitHub Actions cron for this time in this server's time zone: {utc.tm_min} {utc.tm_hour} * * *")
    st.subheader("Email preview")
    st.iframe(html, height=750)
