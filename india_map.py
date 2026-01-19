import os
import requests
import pandas as pd
import plotly.graph_objects as go

print("=== India Map: Age-group Shares (Latest Month, Dropdown) ===")

BASE_DIR = os.path.dirname(__file__)
state_month_path = os.path.join(BASE_DIR, "state_month_age_share.csv")

# 1. Load state-month data
df = pd.read_csv(state_month_path)

# 2. Latest month
latest_month = df["year_month"].max()
print("Latest month:", latest_month)

latest = df[df["year_month"] == latest_month].copy()

# 3. Keep needed columns
latest = latest[["state", "share_0_5", "share_5_17", "share_18_plus"]]

# 4. Clean numeric
for col in ["share_0_5", "share_5_17", "share_18_plus"]:
    latest[col] = pd.to_numeric(latest[col], errors="coerce")

latest = latest.dropna(subset=["share_0_5", "share_5_17", "share_18_plus"])

# 5. Clean state names
latest["state"] = latest["state"].astype(str).str.strip()

replace_map = {
    "Andaman & Nicobar Islands": "Andaman & Nicobar Island",
    "Dadra & Nagar Haveli": "Dadra and Nagar Haveli",
    "Dadra & Nagar Haveli and Daman & Diu": "Dadra and Nagar Haveli",
    "Jammu & Kashmir": "Jammu & Kashmir",
    "Uttaranchal": "Uttarakhand",
    "100000": None,
}
latest["state"] = latest["state"].replace(replace_map)
latest = latest.dropna(subset=["state"])

print("States in latest data:", sorted(latest["state"].unique()))

# 6. Load Plotly-friendly India GeoJSON
geo_url = (
    "https://gist.githubusercontent.com/jbrobst/"
    "56c13bbbf9d97d187fea01ca62ea5112/raw/"
    "e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson"
)
india_geojson = requests.get(geo_url).json()
print("Loaded features:", len(india_geojson["features"]))

# 7. Age groups config
age_configs = [
    ("share_0_5", "0–5 share"),
    ("share_5_17", "5–17 share"),
    ("share_18_plus", "18+ share"),
]

# 8. Create figure with one choropleth per age group (toggle via dropdown)
fig = go.Figure()

for i, (col, label) in enumerate(age_configs):
    visible = True if i == 0 else False
    z_vals = latest[col]
    fig.add_choropleth(
        geojson=india_geojson,
        locations=latest["state"],
        z=z_vals,
        featureidkey="properties.ST_NM",
        colorscale="YlOrRd",
        zmin=float(z_vals.min()),
        zmax=float(z_vals.max()),
        marker_line_color="black",
        marker_line_width=0.3,
        colorbar_title=label,
        visible=visible,
        name=label,
    )

# 9. Dropdown buttons
buttons = []
for i, (col, label) in enumerate(age_configs):
    visibility = [False] * len(age_configs)
    visibility[i] = True
    buttons.append(
        dict(
            label=label,
            method="update",
            args=[
                {"visible": visibility},
                {"title": f"India Aadhaar Age-group Share – {label} – {latest_month}"},
            ],
        )
    )

fig.update_layout(
    title=f"India Aadhaar Age-group Share – 0–5 share – {latest_month}",
    geo=dict(
        fitbounds="locations",
        visible=False,
    ),
    margin={"r": 0, "t": 40, "l": 0, "b": 0},
    updatemenus=[
        dict(
            active=0,
            buttons=buttons,
            direction="down",
            x=0.01,
            xanchor="left",
            y=1.05,
            yanchor="bottom",
        )
    ],
)

html_path = os.path.join(BASE_DIR, "india_children_share_map_multi.html")
fig.write_html(html_path)
print("✓ Saved interactive multi-age map:", html_path)

print("=== MAP DONE ===")
