#EMPLOYMENT STATS PAGE
import pandas as pd
import streamlit as st
import plotly.express as px
import numpy as np
from numpy.random import default_rng as rng

st.set_page_config(page_title="Employment", layout="wide")
with st.container(border=True):
  st.title("BLS DASHBOARD -- EMPLOYMENT STATISTICS")
  st.markdown("_a statistical overview of the U.S. labor market_")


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
<a class="nav-btn" href="#employment-pulse">Employment Pulse</a>
<a class="nav-btn" href="#state-map-animation">States of the Union</a>
""", unsafe_allow_html=True)

#connecting everything to streamlit and loading the dashboard
@st.cache_data
def load_data():
    return pd.read_csv("data/bls_data.csv", index_col="date", parse_dates=True)

df = load_data()

#show metrics, from streamlit API reference
st.header("Employment :red[_pulse_] :red[:material/pulse_alert:]", anchor="employment-pulse", divider="gray")
st.write("_let's look big picture: how is employment doing?_")
highlights = df[["US Nonfarm Employment", "US Private Industry Employment", "US Government Employment"]].dropna()
metric_highlights = {
    "US Nonfarm Employment": "US Total Nonfarm Employment",
    "US Private Industry Employment": "US Private Industry Employment",
    "US Government Employment": "US Government Employment",
    }
#pulling only the employment data here
row = st.container(horizontal=True)
with row:
    for col_name, label in metric_highlights.items():
        series = df[col_name].dropna()
        if len(series) < 2:
            st.metric(label, "N/A", border=True)
            continue
        latest_period = series.index[-1].strftime("%B %Y") #this is the latest observation date in the series so I can tell when dashboard is updated
        latest_val = series.iloc[-1] * 1000 #in thousands of jobs
        delta = (series.iloc[-1] - series.iloc[-2]) * 1000 #calculating the change between momths and ensuring its in thousands of jobs

        st.metric(
            label=label,
            value=f"{latest_val:,.0f} jobs",
            delta=f"{delta:,.0f}",
            help=f"Latest observation: {latest_period}. Change is vs. the prior month.",
            border=True,
        ) #here is the actual metric, adding the label, a note, and the delta to show the change from the prior month

#now I want to add another container to show unemployment, so I will just do a basic line graph
unemploy_df = df[["US Unemployment Rate"]].copy()
unemploy_df.index = pd.to_datetime(unemploy_df.index)
unemploy_df = unemploy_df.sort_index().dropna(subset=["US Unemployment Rate"])
#so I found the echart option on the streamlit API reference, and it looked cool so I am adding it. 
#NOTE: streamlit has to be updated to like 1.6 to use this, so I ran pip install --upgrade streamlit to get the latest version. 
x_labels = unemploy_df.index.strftime("%Y-%m").tolist()
y_values = [
    None if pd.isna(val) else round(float(val), 2)
    for val in unemploy_df["US Unemployment Rate"]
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
        "name": "Unemployment Rate (%)",
        "axisLabel": {"formatter": "{value}%"},
    },
    "series": [
        {
            "name": "US Unemployment Rate",
            "type": "line",
            "data": y_values,
        }
    ],
}

with st.container(border=True):
    st.caption("US Unemployment Rate", help="Monthly unemployment rate in the United States, in percentage points.")
    st.echarts_chart(option)

st.header("_States_ of the union :material/gavel:", anchor="state-map-animation", divider="gray")
st.write("_the country zoomed in: which states are thriving and which are declining?_")

#state map animation
#going to do state map by percent change over the year
states = df.loc[:, df.columns.str.len() == 2]
#doing average by year because monthly change will be too difficult to see on a plot
annual = states.groupby(states.index.year).mean()
#since this may be affected by state population, I need to calculate the percent change over the year
annual_pct_change = (annual.pct_change(axis=0) * 100).iloc[1:]
annual_pct_change.index.name = "year"

statemap_df = annual_pct_change.reset_index().melt(id_vars="year", var_name="state",
                                value_name="pct_change")

#when I first made this map the range by year was all over the place
#I am going to set the range by the 95th percentile of the absolute value of the percent change to make it more readable.
limit = statemap_df["pct_change"].abs().quantile(0.95)
state_pct_change = px.choropleth(
    statemap_df,
    locations="state",
    locationmode="USA-states",
    color="pct_change",
    scope="usa",
    animation_frame="year",
    color_continuous_scale="RdBu",
    range_color=[-limit, limit],
    custom_data=["state", "pct_change", "year"],
    labels={"pct_change": "Percent Change", "state": "State", "year": "Year"}
)
#making the hover prettier across all years
hover_template = (
    "<b>%{customdata[0]}</b><br>"
    "Percent Change: %{customdata[1]:.2f}%<br>"
    "Year: %{customdata[2]}"
    "<extra></extra>"
)

state_pct_change.update_traces(
    hovertemplate=hover_template,
    marker_line_color="white",
    marker_line_width=0.5,
    marker_opacity=0.8,
)

for frame in state_pct_change.frames:
    frame.data[0].hovertemplate = hover_template 

#fixing the slide labels
state_pct_change.update_layout(
    sliders=[
        dict(
            currentvalue={"prefix": "Year: "}
        )
    ],
    coloraxis_colorbar=dict(
        ticksuffix="%",
    )
)

with st.container(border=True):
    st.caption("Average Percent Change in Non-Farm Employment by State (Yearly)", help="Average percent change in non-farm employment by state, calculated from the monthly data. The color scale represents the percent change, with red indicating a decrease and blue indicating an increase. The animation allows you to see how the percent change varies over the years.")
    st.plotly_chart(state_pct_change)
