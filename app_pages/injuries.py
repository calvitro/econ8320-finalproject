#ILLNESS AND INJURY
import pandas as pd
import streamlit as st
import plotly.express as px
import numpy as np
from numpy.random import default_rng as rng


st.set_page_config(page_title="Illness and Injury", layout="wide")
with st.container(border=True):
  st.title("BLS DASHBOARD -- ILLNESS AND INJURY")
  st.markdown("_a statistical overview of the illness and injury data of the U.S. private industry_")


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
<a class="nav-btn" href="#injury-illness">Injury & Illness</a>
<a class="nav-btn" href="#impact">The Impact</a>
""", unsafe_allow_html=True)

#connecting everything to streamlit and loading the dashboard
@st.cache_data
def load_data():
    return pd.read_csv("data/bls_data.csv", index_col="date", parse_dates=True)

df = load_data()

#show metrics, from streamlit API reference
st.header("Injury & illness :material/healing:", anchor="injury-illness", divider="gray")
st.write("_safety first: how are injuries and illness rates changing?_")
inj_ill = df[["US Private Industry Injury Rate", "US Private Industry Illness Rate"]].dropna()
inj_highlights = {
    "US Private Industry Injury Rate": ("Injury rate, private industry", "100"),
    "US Private Industry Illness Rate": ("Illness rate, private industry", "10,000"),
    }
#pulling only the illness/injury data here
row = st.container(horizontal=True)
with row:
    for col_name, (label, base) in inj_highlights.items():
        series = df[col_name].dropna()
        if series.empty:
            st.metric(label, "N/A", border=True)
            continue
        latest_date = series.index[-1]
        latest_val = series.iloc[-1]
        prior = series.get(latest_date - pd.DateOffset(years=1))
        delta = None if prior is None else f"{latest_val - prior:+.1f} vs. prior year"
        st.metric(
            label=label,
            value=f"{latest_val:.1f} per {base}",
            delta=delta,
            delta_color="inverse",  #changing so the decrease is "good"
            help=f"{latest_date:%Y} annual rate: recordable cases per {base} full-time equivalent workers.",
            chart_type="line",
            chart_data=series,
            border=True,
        ) #here is the actual metric, adding the label, a note, and the delta to show the change from the prior month

st.header("The _impact_ :material/health_and_safety:", anchor="impact", divider="gray")
st.write("_how do these rates impact missed work, transfers, and restrictions?_")
impact_df = df[["US Private Industry Injury Rate", "US Private Industry Illness Rate","Rate of Cases with Effects"]].dropna()
impact_df["US Private Industry Illness Rate"] /= 100
impact_df.index = impact_df.index.year.astype(str)

#decided to do all three on one page, so I had to change the rate to be per 100 full-time workers for the illness rate to make it comparable to the other two rates. I also had to change the index to be just the year so that it would be easier to read and compare.
#wanted to be able to change the hovers here so I used the px.line this time.
impactfig = px.line(impact_df, 
    y=["US Private Industry Injury Rate", "US Private Industry Illness Rate","Rate of Cases with Effects"],
    labels={
        "value": "Rate (per 100 full-time workers)",
        "date": "Year",
        "variable": "Rate Type",
    })
hover_template = (
    "Year: %{x}<br>"
    "Rate: %{y:.2f}<br>"
    "<extra></extra>"
)

impactfig.update_traces(
    hovertemplate=hover_template,

)

with st.container(border=True):
    st.caption("Injury and Illness Rates (per 100 full-time workers)",
               help="Annual rates in U.S. private industry. \"Effects\" refers to the rate of cases with days away from work, job transfer, or restriction per 100 full-time workers.")
    st.plotly_chart(impactfig)
