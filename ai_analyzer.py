"""Groq analysis of real API data, with a rule-based fallback."""
import json
import requests
import config

PROMPT = """You are a weather briefing assistant. Use ONLY the JSON data given. Never invent
values, alerts or road conditions. Call 'current' values observed and 'next_24h'/'daily' values
forecasts. If something is missing, say it is unavailable. Units: C, km/h, %, ug/m3.
AQI is OpenWeather's 1 (good) to 5 (very poor). Under 250 words, plain text, with these headings:
Summary, Rain and temperature, Travel (bike and car), Outdoor activities, Precautions."""


def fallback(data: dict) -> str:
    c, a = data["current"], data["air"]
    rain = max(s["rain_pct"] for s in data["forecast"]["next_24h"])
    bike = "not advised" if rain >= 60 or c["wind_kmh"] >= 40 else "use caution" if rain >= 30 else "suitable"
    car = "drive with caution" if rain >= 60 else "suitable"
    return (f"Summary: observed {c['temp']} C, {c['condition'].lower()}.\n"
            f"Forecast: peak rain probability {rain}% in the next 24 hours.\n"
            f"Travel: bike {bike}; car {car}.\nOutdoor activities: {a['advice']}\n"
            f"Precautions: {'carry rain protection' if rain >= 30 else 'stay hydrated'}.")


def analyze(data: dict) -> tuple[str, str]:
    """Return (text, source)."""
    slim = {"current": data["current"], "air": data["air"],
            "next_24h": data["forecast"]["next_24h"], "daily": data["forecast"]["daily"]}
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {config.require('GROQ_API_KEY')}"},
            json={"model": config.get("GROQ_MODEL", "openai/gpt-oss-120b"),
                  "temperature": 0.2, "max_completion_tokens": 2000, "reasoning_effort": "low",
                  "messages": [{"role": "system", "content": PROMPT},
                               {"role": "user", "content": json.dumps(slim)}]},
            timeout=30)
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"].strip()
        if text:
            return text, "Groq AI"
    except (ValueError, KeyError, IndexError, AttributeError, requests.RequestException):
        pass
    return fallback(data), "Rule-based summary (Groq unavailable)"
