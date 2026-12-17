"""Fetch India, World and AI/Tech news using GNews API."""

import requests
import config


def get_news(category, query, max_results=5):
    api_key = config.get("GNEWS_API_KEY")

    if not api_key:
        return []

    url = "https://gnews.io/api/v4/search"

    params = {
        "q": query,
        "lang": "en",
        "max": max_results,
        "apikey": api_key
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        articles = response.json().get("articles", [])

        return [
            {
                "title": article.get("title", ""),
                "description": article.get("description", ""),
                "url": article.get("url", ""),
                "source": article.get("source", {}).get("name", ""),
                "published": article.get("publishedAt", "")
            }
            for article in articles
        ]

    except requests.RequestException:
        return []


def get_all_news():
    return {
        "india": get_news("India", "India latest news"),
        "world": get_news("World", "World international latest news"),
        "technology": get_news(
            "AI & Technology",
            "artificial intelligence technology latest news"
        )
    }
