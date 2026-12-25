import streamlit as st

from sql_srs.ui.layout import ICON, ISSUES_URL, LOGO, apply_style
from sql_srs.ui.pages import PAGES
from sql_srs.ui.state import is_demo

st.set_page_config(
    page_title="SQL-SRS",
    page_icon=ICON,
    layout="wide",
    menu_items={"Report a bug": ISSUES_URL},
)
st.logo(LOGO, size="large")
apply_style()
page = st.navigation(list(PAGES.values()), position="top")
if is_demo():
    st.caption("Demo with sample progress. Yours is lost when you close the tab.")
page.run()
