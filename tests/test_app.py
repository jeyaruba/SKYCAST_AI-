import pytest
import config
from air_quality import parse_air
from ai_analyzer import fallback
from email_service import build_html, valid_email
from forecast_service import parse_forecast
from weather_service import WeatherError, parse_current, validate_city

W = [{"description": "light rain", "icon": "10d"}]


def sample():
    current = parse_current({"name": "<City>", "coord": {"lat": 1, "lon": 2}, "dt": 0, "weather": W,
                             "main": {"temp": 25, "feels_like": 26, "humidity": 70, "pressure": 1010},
                             "wind": {"speed": 10}})
    forecast = parse_forecast({"list": [{"dt": i * 10800, "main": {"temp": 20 + i}, "pop": 0.7,
                                         "weather": W} for i in range(10)]})
    data = {"current": current, "forecast": forecast, "air": parse_air({})}
    data.update(summary=fallback(data), source="test")
    return data


def test_processing():
    data = sample()
    assert data["current"]["wind_kmh"] == 36
    assert data["current"]["visibility_km"] is None
    assert len(data["forecast"]["next_24h"]) == 8
    assert "bike not advised" in data["summary"]


def test_email_template_escapes():
    html = build_html(sample())
    assert "Weather Briefing" in html and "&lt;City&gt;" in html and "<City>" not in html


def test_missing_key(monkeypatch):
    monkeypatch.setattr(config, "get", lambda *a: "")
    with pytest.raises(ValueError, match="Missing setting"):
        config.require("GROQ_API_KEY")


def test_validation():
    assert valid_email("a@b.com") and not valid_email("a@b")
    assert validate_city("New York,US") and validate_city("கோயம்புத்தூர்")
    with pytest.raises(WeatherError):
        validate_city("123")
    with pytest.raises(WeatherError):
        parse_forecast({})
