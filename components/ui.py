from html import escape
from pathlib import Path
import plotly.graph_objects as go
import streamlit as st


def load_css() -> None:
    css = (Path(__file__).parents[1] / "assets" / "style.css").read_text()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def cards(items: dict) -> None:
    html = "".join(f"<div class='card'><span>{escape(k)}</span><b>{escape(str(v))}</b></div>"
                   for k, v in items.items())
    st.markdown(f"<div class='grid'>{html}</div>", unsafe_allow_html=True)


def chart(x, y, title: str, kind: str = "line") -> None:
    trace = go.Bar(x=x, y=y) if kind == "bar" else go.Scatter(x=x, y=y, mode="lines+markers")
    fig = go.Figure(trace)
    fig.update_layout(title=title, template="plotly_dark", height=320,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch")
