#HOME
import streamlit as st
from st_clickable_images import clickable_images
import base64
from pathlib import Path
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

#I decided to add the page explorer as widgets as well as side bar navigation tabs. 
#I decided to showcase a screenshot from the relevant graphs for each section, but it took me a long time to play around with getting these URLs to work properly as clickable images
#(thanks to: https://discuss.streamlit.io/t/custom-component-to-display-clickable-images/21604)

#setting page titles and basic information, same as every other page.
st.set_page_config(page_title="BLS DASHBOARD", layout="wide")
PAGES = [
    {"title": "Employment", "image": "photos/employment.png", "page": "app_pages/employment.py"},
    {"title": "Injuries & Illness", "image": "photos/illness.png", "page": "app_pages/injuries.py"},
    {"title": "Imports & Exports",     "image": "photos/imports.png",     "page": "app_pages/trade.py"},
]

TILES_PER_ROW = 4
TILE_SIZE = 200  # px, square

#getting a path to the images for the clickable images. 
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
#claude helped me make this look right (the px and size of the containers would not work properly until I added the width and height to the container, and then it worked)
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

#had claude help me to fix my timing issues to make a countdown. decided that a metric counter would be easiest, but did not know the specifics of the UTC, etc. 
#easy way to show the countdown to the next data pull from the BLS API.
LOCAL_TZ = ZoneInfo("America/Chicago")

def next_run_utc() -> datetime:
    """Once a month, matching cron '17 14 10 * *'."""
    now = datetime.now(timezone.utc)
    candidate = now.replace(day=10, hour=14, minute=17, second=0, microsecond=0)
    if candidate <= now:
        year = now.year + (now.month == 12)
        month = now.month % 12 + 1
        candidate = candidate.replace(year=year, month=month)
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
    st.caption("_data are scheduled to be pulled from the BLS API every month_")

st.subheader("Data refresh countdown :material/schedule:")
with st.container(border=True):
    countdown()

#now just adding a little disclaimer thing at the bottom.
with st.container(border=True):
    st.write("About my dashboard :material/info:")
    st.markdown(
        "_this dashboard was last updated 14 december, 2026. all data is sourced from the u.s. bureau of labor statistics. data are pulled monthly, though many datasets are updated quarterly or annually. dashboard developed for university of nebraska at omaha econ 8320 final project._"
    )