"""3-hour forecast steps and daily summaries (next 5 days)."""
from weather_service import WeatherError, call, local_time


def parse_forecast(d: dict) -> dict:
    offset = d.get("city", {}).get("timezone", 0)
    steps = []
    for item in d.get("list", []):
        try:
            t = local_time(item["dt"], offset)
            steps.append({
                "time": t.strftime("%d %b %I %p"), "date": t.date().isoformat(),
                "temp": round(item["main"]["temp"], 1),
                "rain_pct": round(item.get("pop", 0) * 100),
                "condition": item["weather"][0]["description"].capitalize(),
                "icon": item["weather"][0]["icon"],
            })
        except (KeyError, IndexError, TypeError):
            continue  # skip incomplete entries
    if not steps:
        raise WeatherError("Forecast data is unavailable.")
    days = {}
    for s in steps:
        days.setdefault(s["date"], []).append(s)
    daily = [{"date": date, "min": min(x["temp"] for x in v), "max": max(x["temp"] for x in v),
              "rain_pct": max(x["rain_pct"] for x in v),
              "condition": v[len(v) // 2]["condition"]} for date, v in days.items()]
    return {"next_24h": steps[:8], "steps": steps, "daily": daily[:5]}


def get_forecast(lat: float, lon: float) -> dict:
    return parse_forecast(call("forecast", lat=lat, lon=lon, units="metric"))
