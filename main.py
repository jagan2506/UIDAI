import pandas as pd
import os

print("=== UIDAI Children Left Behind Analysis (All Age Shares) ===")

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")

files = [
    "file1.xlsx",
    "file2.xlsx",
    "file3.xlsx",
]

dfs = []
for fname in files:
    fpath = os.path.join(DATA_DIR, fname)
    print(f"Reading {fname} as CSV...")
    df = pd.read_csv(fpath)
    dfs.append(df)

combined = pd.concat(dfs, ignore_index=True)
print("Combined shape:", combined.shape)

combined.columns = [c.strip().lower() for c in combined.columns]
print("Columns:", combined.columns)

combined["date"] = pd.to_datetime(combined["date"], dayfirst=True)
combined["year_month"] = combined["date"].dt.to_period("M").astype(str)

combined["total_all_ages"] = (
    combined["age_0_5"] +
    combined["age_5_17"] +
    combined["age_18_greater"]
)

combined["share_0_5"] = combined["age_0_5"] / combined["total_all_ages"]
combined["share_5_17"] = combined["age_5_17"] / combined["total_all_ages"]
combined["share_18_plus"] = combined["age_18_greater"] / combined["total_all_ages"]

combined["share_0_5"] = combined["share_0_5"].fillna(0)
combined["share_5_17"] = combined["share_5_17"].fillna(0)
combined["share_18_plus"] = combined["share_18_plus"].fillna(0)

combined.to_csv(os.path.join(BASE_DIR, "combined_clean.csv"), index=False)
print("✓ Saved: combined_clean.csv")

# State + month aggregation with all shares
state_month = (
    combined.groupby(["state", "year_month"], as_index=False)
    .agg({
        "age_0_5": "sum",
        "age_5_17": "sum",
        "age_18_greater": "sum",
        "total_all_ages": "sum"
    })
)

state_month["share_0_5"] = state_month["age_0_5"] / state_month["total_all_ages"]
state_month["share_5_17"] = state_month["age_5_17"] / state_month["total_all_ages"]
state_month["share_18_plus"] = state_month["age_18_greater"] / state_month["total_all_ages"]

state_month.to_csv(os.path.join(BASE_DIR, "state_month_age_share.csv"), index=False)
print("✓ Saved: state_month_age_share.csv")

# District latest month for 0–5 focus (still useful)
latest_month = state_month["year_month"].max()
print("Latest month:", latest_month)

latest = combined[combined["year_month"] == latest_month]
district_latest = (
    latest.groupby(["state", "district"], as_index=False)
    .agg({
        "age_0_5": "sum",
        "age_5_17": "sum",
        "age_18_greater": "sum",
        "total_all_ages": "sum"
    })
)
district_latest["share_0_5"] = district_latest["age_0_5"] / district_latest["total_all_ages"]
district_latest.to_csv(
    os.path.join(BASE_DIR, "district_latest_children_share.csv"),
    index=False
)
print("✓ Saved: district_latest_children_share.csv")

print("=== MAIN DONE ===")
