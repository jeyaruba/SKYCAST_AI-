"""OpenWeather requests and current-weather processing."""
import re
from datetime import datetime, timedelta, timezone
import requests
import config

BASE = "https://api.openweathermap.org/data/2.5/"


class WeatherError(Exception):
    pass


def validate_city(city: str) -> str:
    city = (city or "").strip()
    if not re.fullmatch(r"[^\W\d_](?:[\w .,'()-]|[\u0900-\u0DFF]){1,79}", city):
        raise WeatherError("Enter a valid city name, for example Coimbatore or London,GB.")
    return city


def call(endpoint: str, **params) -> dict:
    params["appid"] = config.require("OPENWEATHER_API_KEY")
    try:
        r = requests.get(BASE + endpoint, params=params, timeout=10)
    except requests.Timeout:
        raise WeatherError("The weather service timed out. Try again.") from None
    except requests.RequestException:  # message would expose the key in the URL
        raise WeatherError("Network error. Check your connection.") from None
    messages = {401: "OpenWeather rejected the API key.", 404: "City not found.",
                429: "OpenWeather rate limit reached. Wait a minute."}
    if r.status_code != 200:
        raise WeatherError(messages.get(r.status_code, f"Weather API error ({r.status_code})."))
    try:
        return r.json()
    except ValueError:
        raise WeatherError("The weather service returned unreadable data.") from None


def local_time(ts: int, offset: int) -> datetime:
    return datetime.fromtimestamp(ts, timezone(timedelta(seconds=offset)))


def parse_current(d: dict) -> dict:
    try:
        offset, w, m = d.get("timezone", 0), d["weather"][0], d["main"]
        clock = lambda ts: local_time(ts, offset).strftime("%I:%M %p") if ts else "N/A"
        return {
            "city": d["name"], "country": d.get("sys", {}).get("country", ""),
            "lat": d["coord"]["lat"], "lon": d["coord"]["lon"],
            "observed": local_time(d["dt"], offset).strftime("%d %b %Y, %I:%M %p"),
            "temp": round(m["temp"], 1), "feels_like": round(m["feels_like"], 1),
            "condition": w["description"].capitalize(), "icon": w["icon"],
            "humidity": m["humidity"], "pressure": m["pressure"],
            "wind_kmh": round(d.get("wind", {}).get("speed", 0) * 3.6, 1),
            "visibility_km": round(d["visibility"] / 1000, 1) if "visibility" in d else None,
            "sunrise": clock(d.get("sys", {}).get("sunrise")),
            "sunset": clock(d.get("sys", {}).get("sunset")),
        }
    except (KeyError, IndexError, TypeError):
        raise WeatherError("Current weather data is incomplete.") from None


def get_current(city: str) -> dict:
    return parse_current(call("weather", q=validate_city(city), units="metric"))
