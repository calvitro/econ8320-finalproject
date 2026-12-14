import pandas as pd
import streamlit as st
import plotly.express as px
import numpy as np
from numpy.random import default_rng as rng


pg = st.navigation([st.Page("app_pages/home.py", title="Home", icon=":material/home:"), st.Page("app_pages/employment.py", title="Employment", icon=":material/work:"), st.Page("app_pages/injuries.py", title="Injuries & Illness", icon=":material/health_and_safety:"), st.Page("app_pages/trade.py", title="Imports & Exports", icon=":material/local_shipping:")])
pg.run()
