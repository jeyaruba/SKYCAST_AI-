"""OpenWeather Air Pollution API (AQI scale 1-5)."""
from weather_service import WeatherError, call

LEVELS = {
    1: ("Good", "Fine for all outdoor activities."),
    2: ("Fair", "Fine for most people. Very sensitive people should watch for symptoms."),
    3: ("Moderate", "Sensitive groups should limit long, hard outdoor exercise."),
    4: ("Poor", "Reduce outdoor exertion. Consider a mask."),
    5: ("Very Poor", "Avoid outdoor exercise. Keep windows closed and wear a mask outside."),
}
UNKNOWN = {"aqi": None, "category": "Unavailable", "advice": "Air quality data is unavailable.",
           "pm2_5": None, "pm10": None}


def parse_air(d: dict) -> dict:
    try:
        item = d["list"][0]
        aqi = item["main"]["aqi"]
        category, advice = LEVELS[aqi]
        return {"aqi": aqi, "category": category, "advice": advice,
                "pm2_5": item["components"].get("pm2_5"), "pm10": item["components"].get("pm10")}
    except (KeyError, IndexError, TypeError):
        return dict(UNKNOWN)


def get_air(lat: float, lon: float) -> dict:
    try:
        return parse_air(call("air_pollution", lat=lat, lon=lon))
    except WeatherError:
        return dict(UNKNOWN)
