"""Daily weather and news email delivery."""

import argparse
import json
import logging
import time
from datetime import datetime
from pathlib import Path

import config
from air_quality import get_air
from ai_analyzer import analyze
from email_service import build_html, send_email
from forecast_service import get_forecast
from weather_service import get_current
from news_service import get_all_news

SCHEDULE = Path(__file__).parent / "schedule.json"


def build_report(city: str) -> dict:
    current = get_current(city)

    data = {
        "current": current,
        "forecast": get_forecast(current["lat"], current["lon"]),
        "air": get_air(current["lat"], current["lon"])
    }

    data["summary"], data["source"] = analyze(data)

    # Fetch daily news
    data["news"] = get_all_news()

    return data


def load_schedule() -> dict:
    if SCHEDULE.exists():
        return json.loads(SCHEDULE.read_text())

    return {
        "city": config.require("REPORT_CITY"),
        "recipient": config.require("REPORT_RECIPIENT"),
        "time": config.get("REPORT_TIME", "07:00")
    }


def send_report(job: dict) -> None:
    data = build_report(job["city"])

    html = build_html(data)

    send_email(
        job["recipient"],
        f"SkyCast Weather & News Briefing: {data['current']['city']}",
        html
    )

    logging.info("Weather and News report sent.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    once = parser.parse_args().once

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(message)s"
    )

    if once:
        send_report(load_schedule())
        return

    last_sent = None

    while True:
        try:
            job, now = load_schedule(), datetime.now()

            if now.strftime("%H:%M") == job["time"] and last_sent != now.date():
                last_sent = now.date()
                send_report(job)

        except Exception as error:
            logging.error("Delivery failed: %s", error)

        time.sleep(20)


if __name__ == "__main__":
    main()
