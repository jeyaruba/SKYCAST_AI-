"""Settings from environment variables, .env or Streamlit Secrets."""
import os
from dotenv import load_dotenv

load_dotenv()


def get(name: str, default: str = "") -> str:
    if os.getenv(name):
        return os.environ[name].strip()
    try:
        import streamlit as st
        return str(st.secrets.get(name, default)).strip()
    except Exception:  # no secrets file
        return default


def require(name: str) -> str:
    value = get(name)
    if not value or value.startswith("your_"):
        raise ValueError(f"Missing setting {name}. Add it to .env or Streamlit Secrets.")
    return value
