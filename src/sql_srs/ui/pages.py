"""Pages of the app, in the order of the menu."""

import streamlit as st

from sql_srs.ui.dashboard import dashboard
from sql_srs.ui.exercises import exercises
from sql_srs.ui.home import home
from sql_srs.ui.layout import ICONS
from sql_srs.ui.practice import practice
from sql_srs.ui.settings import settings

PAGES = {
    "home": st.Page(home, title="Home", icon=ICONS["home"], default=True),
    "practice": st.Page(practice, title="Practice", icon=ICONS["practice"]),
    "exercises": st.Page(exercises, title="Exercises", icon=ICONS["exercises"]),
    "dashboard": st.Page(dashboard, title="Dashboard", icon=ICONS["dashboard"]),
    "settings": st.Page(settings, title="Settings", icon=ICONS["settings"]),
}
