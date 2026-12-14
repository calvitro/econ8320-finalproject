import os
import datetime as dt
from pathlib import Path

import pandas as pd
import requests

#adding the URL. following the guidance from https://bd-econ.com/blsapi.html for the basic requests
url = 'https://api.bls.gov/publicAPI/v2/timeseries/data/'
data_path = Path("data/bls_data.csv")
first_year = 2008

BLS_KEY = os.environ.get("BLS_KEY")
if not BLS_KEY:
    import config
    BLS_KEY = config.bls_key
    
#I want state specific data, so I need to create a dictionary of state abbreviations and their corresponding FIPS codes. 
#I noticed a pattern as I manually started adding every single state series and realized this was a waste of my time, so this was the solution.
STATES = {
    "01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT","10":"DE",
    "11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL","18":"IN","19":"IA",
    "20":"KS","21":"KY","22":"LA","23":"ME","24":"MD","25":"MA","26":"MI","27":"MN",
    "28":"MS","29":"MO","30":"MT","31":"NE","32":"NV","33":"NH","34":"NJ","35":"NM",
    "36":"NY","37":"NC","38":"ND","39":"OH","40":"OK","41":"OR","42":"PA","44":"RI",
    "45":"SC","46":"SD","47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA",
    "54":"WV","55":"WI","56":"WY",
}

#creating a dictionary of each of the series I want
series_dictionary = {
    "CES0000000001": "US Nonfarm Employment",
    "CES0500000001": "US Private Industry Employment",
    "CES9000000001": "US Government Employment",
    "LNS14000000": "US Unemployment Rate",
    "EIUIR": "US Imports",
    "EIUIQ": "US Exports",
    "ISU00000000011100": "US Private Industry Injury Rate",
    "ISU00000000001100": "US Private Industry Illness Rate",
    "ISU00000000032100": "Rate of Cases with Effects",
}
series_dictionary.update({f"SMS{fips}000000000000001": abbr for fips, abbr in STATES.items()})
series = list(series_dictionary)


#realized some of the series have different periods, so I needed to create a function to convert the period to a date.
def to_date(row):
    """A function to convert the period to a date. 
    This function converts monthly, quarterly, and annual periods to a date format that can be used in pd DataFrame."""
    p = row['period']
    if p.startswith('M') and p != 'M13':      # monthly
        return pd.Timestamp(int(row['year']), int(p[1:]), 1)
    if p.startswith('Q'):                     # quarterly
        return pd.Timestamp(int(row['year']), (int(p[1:]) - 1) * 3 + 1, 1)
    if p.startswith('A') and p != "A01" or p == "A01":
        return pd.Timestamp(int(row["year"]), 1, 1)
    return pd.NaT  

#claude helped me fix my request because I tried to pull more series than API v2 allows apparently due to the 50 series limit. 
#I also added a check for the request status to make sure it was successful since I was having issues with this.
def fetch(ids, start_year, end_year):
    out = []
    for i in range(0, len(ids), 50): #capping at the 50 series limit
        r = requests.post(url, json={
            "seriesid": ids[i:i + 50],
            "startyear": str(start_year),
            "endyear": str(end_year),
            "registrationkey": BLS_KEY,
        }, timeout=60).json()
        if r.get("status") != "REQUEST_SUCCEEDED":
            raise RuntimeError(f"BLS API error: {r.get('message')}")
        out += r["Results"]["series"]
    return out

#now building the DataFrame. 
def dataframe (results):
    frames = {}
    for item in results:
        rows = item.get('data', [])
        idx = [to_date(r) for r in rows]
        vals = pd.to_numeric([r['value'] for r in rows], errors='coerce') #had an error where some of the values were '-' so this is the fix I found online
        ser = pd.Series(vals, index=idx)
        ser = ser[ser.index.notna()]
        ser = ser[~ser.index.duplicated(keep = "last")].sort_index()
        col_name = series_dictionary[item['seriesID']]
        frames[col_name] = ser
    expected_cols = list(series_dictionary.values())
    df = pd.DataFrame(frames).sort_index()
    return df.reindex(columns=expected_cols)

#fetch data and merge with existing data for automatic updates
def main():
    today = dt.date.today()
    if data_path.exists() and data_path.stat().st_size > 0:
        old = pd.read_csv(data_path, index_col=0, parse_dates=True).sort_index()
        expected = list(series_dictionary.values())
        missing = [c for c in expected if c not in old.columns or old[c].dropna().empty]
        if missing: 
            start = first_year
        else:
            start = max(first_year, today.year - 1) #overlap by a year, tip found online to catch things that weren't fully updated at each run
    else:
        old = pd.DataFrame()
        start = first_year
    new = dataframe(fetch(list(series), start, today.year))
    if old.empty:
        combined = new
    else:
        combined = new.combine_first(old).sort_index()
#merge new and old data for updated dataframe
    combined = combined.reindex(columns = list(series_dictionary.values()))
#saving the data to the csv file for use in the dashboard
    data_path.parent.mkdir(exist_ok=True)
    combined.to_csv(data_path, index_label = "date")
    print(f"Saved {len(combined)} rows and {len(combined.columns)} columns to {data_path}")

if __name__ == "__main__":
    main()