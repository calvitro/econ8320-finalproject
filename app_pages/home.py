#HOME
import streamlit as st
from st_clickable_images import clickable_images
import base64
from pathlib import Path
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


st.set_page_config(page_title="BLS DASHBOARD", layout="wide")
PAGES = [
    {"title": "Employment", "image": "photos/employment.png", "page": "app_pages/employment.py"},
    {"title": "Injuries & Illness", "image": "photos/illness.png", "page": "app_pages/injuries.py"},
    {"title": "Imports & Exports",     "image": "photos/imports.png",     "page": "app_pages/trade.py"},
]

TILES_PER_ROW = 4
TILE_SIZE = 200  # px, square

@st.cache_data
def to_data_uri(path: str) -> str:
    suffix = Path(path).suffix.lstrip(".").lower() or "png"
    mime = "jpeg" if suffix == "jpg" else suffix
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return f"data:image/{mime};base64,{data}"

with st.container(border=True):
  st.title("BLS DASHBOARD")
  st.markdown("_welcome to my BLS dashboard._")

st.subheader("Explore the pages :material/query_stats:")
for row_start in range(0, len(PAGES), TILES_PER_ROW):
    row = PAGES[row_start:row_start + TILES_PER_ROW]
    cols = st.columns(TILES_PER_ROW)
    for offset, (col, p) in enumerate(zip(cols, row)):
        with col:
            with st.container(border=True, height=300, width=300): 
                clicked = clickable_images(
                    [to_data_uri(p["image"])],
                    titles=[p["title"]],
                    div_style={"display": "fixed", "justify-content": "center"},
                    img_style={
                        "width": f"{TILE_SIZE}px",
                        "height": f"{TILE_SIZE}px",
                        "object-fit": "cover",
                        "border-radius": "8px",
                        "cursor": "pointer",
                        },
                    key=f"nav_{row_start + offset}",
                    )
                st.markdown(
                    f"<div style='text-align:center'><b>{p['title']}</b></div>",
                    unsafe_allow_html=True,                    )
                if clicked == 0:
                        st.switch_page(p["page"])

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import streamlit as st

LOCAL_TZ = ZoneInfo("America/Chicago")


def next_run_utc() -> datetime:
    """Next Friday 17:00 UTC, matching cron '0 17 * * FRI'."""
    now = datetime.now(timezone.utc)
    days_ahead = (4 - now.weekday()) % 7  # Monday=0, Friday=4
    candidate = (now + timedelta(days=days_ahead)).replace(
        hour=17, minute=0, second=0, microsecond=0
    )
    if candidate <= now:
        candidate += timedelta(days=7)
    return candidate

@st.fragment(run_every=1)  # re-runs every second, only this function
def countdown():
    nxt = next_run_utc()
    remaining = nxt - datetime.now(timezone.utc)
    days = remaining.days
    hours, rem = divmod(remaining.seconds, 3600)
    minutes, seconds = divmod(rem, 60)

    st.metric("Next data refresh in", f"{days}d {hours:02d}h {minutes:02d}m {seconds:02d}s")
    st.caption(f"Scheduled for {nxt.astimezone(LOCAL_TZ):%a %b %d, %I:%M %p %Z}")
    st.caption("_data are scheduled to be pulled from the BLS API every Friday_")

st.subheader("Data refresh countdown :material/schedule:")
with st.container(border=True):
    countdown()

with st.container(border=True):
    st.write("About my dashboard :material/info:")
    st.markdown(
        "_this dashboard was last updated 14 december, 2026. all data is sourced from the u.s. bureau of labor statistics. data are pulled weekly, though many datasets are updated on monthly, quarterly, or annually. dashboard developed for university of nebraska at omaha econ 8320 final project._"
    )