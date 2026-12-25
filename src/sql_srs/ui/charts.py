"""Colors and display shared by the charts."""

import plotly.graph_objects as go
import streamlit as st

ACCENT = "#f97316"
ACCENT_AREA = "rgba(249, 115, 22, 0.25)"
SOLVED = "#0d9488"
FAILED = "#e11d48"
# From no review to many. On a dark background, more is brighter.
ACTIVITY = ("#232a34", "#5f2d10", "#9c4312", "#dd6414", "#fdba74")
GRID = "#2b323d"
SURFACE = "#161b22"
CHART_HEIGHT = 380


def show_chart(figure: go.Figure, key: str, height: int = CHART_HEIGHT) -> None:
    figure.update_layout(height=height, paper_bgcolor=SURFACE, plot_bgcolor=SURFACE)
    st.plotly_chart(figure, key=key, config={"displayModeBar": False})
