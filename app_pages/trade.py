#IMPORTS AND EXPORTS
import pandas as pd
import streamlit as st
import plotly.express as px
import numpy as np
from numpy.random import default_rng as rng

st.set_page_config(page_title="Imports and Exports", layout="wide")
with st.container(border=True):
  st.title("BLS DASHBOARD -- IMPORTS AND EXPORTS")
  st.markdown("_a statistical overview of the imports and exports of the U.S._")


#adding a sidebar to jump to section. If I had multiple pages this would be even more useful, but this will still help with scrolling to correct section.
st.sidebar.title("Jump to section")
#adding CSS styling to make it look like an actual button and not a link
st.sidebar.markdown("""
<style> 
.nav-btn {
    display: block;
    padding: 0.5rem 0.75rem;
    margin-bottom: 0.5rem;
    border: 1px solid rgba(128,128,128,0.4);
    border-radius: 0.5rem;
    text-align: center;
    text-decoration: none !important;
    color: inherit !important;
}
.nav-btn:hover {
    border-color: #8B0000;
    color: #8B0000 !important;
}
</style>
<a class="nav-btn" href="#trade-pulse">Imports and Exports</a>
<a class="nav-btn" href="#ratio">The Comparison</a>
""", unsafe_allow_html=True)

#connecting everything to streamlit and loading the dashboard
@st.cache_data
def load_data():
    return pd.read_csv("data/bls_data.csv", index_col="date", parse_dates=True)

df = load_data()

#show metrics, from streamlit API reference
st.header("Where is the :green[_money_?] :green[:material/currency_exchange:]", anchor="trade-pulse", divider="gray")
st.write("_imports and exports: how does price change overtime?_")
tradehighlights = df[["US Imports", "US Exports"]].dropna()
trade_highlights = {
    "US Imports": "Import Price Index",
    "US Exports": "Export Price Index",
    }
#pulling only the import/export data here
row = st.container(horizontal=True)
with row:
    for col_name, label in trade_highlights.items():
        series = df[col_name].dropna()
        if len(series) < 2:
            st.metric(label, "N/A", border=True)
            continue
        latest_date = series.index[-1]
        latest_val = series.iloc[-1]
        delta = latest_val - series.iloc[-2]
        changes = {}
        for months in (1, 12):
            prior = series.get(latest_date - pd.DateOffset(months=months))
            changes[months] = None if prior is None else (latest_val / prior - 1) * 100

        monthly = "N/A" if changes[1] is None else f"{changes[1]:+.1f}%"
        yearly = None if changes[12] is None else f"{changes[12]:+.1f}% vs. year ago"

        st.metric(
            label=label,
            value=f"{latest_val:.1f}",
            delta=delta,
            delta_color="off",
            chart_type="line",
            chart_data=series,
            help=f"Last updated: {latest_date:%B %Y}. 1-month change: {monthly}. Index values, not dollars.",
            border=True,
        )

st.header("Finding the _balance_ :material/balance:", anchor="ratio", divider="gray")
st.write("_let's compare: how are exports related to imports overtime?_")
comparison = df["US Exports"] / df["US Imports"] * 100
df["price_ratio"] = comparison
#so I found the echart option on the streamlit API reference, and it looked cool so I am adding it. 
#NOTE: streamlit has to be updated to like 1.6 to use this, so I ran pip install --upgrade streamlit to get the latest version. 
x_labels = df.index.strftime("%Y-%m").tolist()
y_values = [
    None if pd.isna(val) else round(float(val), 2)
    for val in df["price_ratio"]
]
#a lot of googling, but I found that with the changes I wanted I pulled out the "option" first before just adding to an st.container
option = {
    "tooltip": {
        "trigger": "axis",
        "valueFormatter": "{value}%",
    },
    "dataZoom": [{"type": "inside"}, {"type": "slider"}],
    "xAxis": {
        "type": "category",
        "data": x_labels,
    },
    "yAxis": {
        "type": "value",
        "scale": True,
        "name": "Exports/Imports (%)",
        "axisLabel": {"formatter": "{value}%"},
    },
    "series": [
        {
            "name": "Exports/Imports",
            "type": "line",
            "data": y_values,
        }
    ],
}

with st.container(border=True):
    st.caption("US Exports/Imports", help="Monthly exports as a percentage of imports in the U.S. A rise indicates stronger export performance relative to imports.")
    st.echarts_chart(option)
