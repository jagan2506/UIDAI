import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
from pandas import Period

print("=== ML Forecasting: 0-5 Aadhaar Enrolments (India-level) ===")

BASE_DIR = os.path.dirname(__file__)
state_month_path = os.path.join(BASE_DIR, "state_month_age_share.csv")

df = pd.read_csv(state_month_path)

# 1. Build India-level monthly series
india = (
    df.groupby("year_month", as_index=False)
      .agg({"age_0_5": "sum"})
      .sort_values("year_month")
)

y = india["age_0_5"].values
months = india["year_month"].values

print("Months available:", len(y))
print("First month:", months[0], "Last month:", months[-1])

# 2. Create supervised dataset (prev 3 months -> next)
def create_dataset(series, window=3):
    X, Y = [], []
    for i in range(len(series) - window):
        X.append(series[i:i+window])
        Y.append(series[i+window])
    return np.array(X), np.array(Y)

window_size = 3
X, Y = create_dataset(y, window=window_size)

n = len(X)
train_size = int(n * 0.8)
X_train, y_train = X[:train_size], Y[:train_size]
X_test, y_test = X[train_size:], Y[train_size:]

# 3. Train model
model = RandomForestRegressor(
    n_estimators=200, max_depth=5, random_state=42
)
model.fit(X_train, y_train)

# 4. Evaluate
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
mape = mean_absolute_percentage_error(y_test, y_pred) * 100

print(f"Test MAE: {mae:.2f}")
print(f"Test MAPE: {mape:.1f}%")

# 5. Forecast next 6 months
last_window = y[-window_size:].copy()
future_forecasts = []
future_months = []

last_period = Period(india["year_month"].iloc[-1])

for step in range(1, 7):
    next_input = last_window.reshape(1, -1)
    next_pred = model.predict(next_input)[0]
    future_forecasts.append(next_pred)

    next_period = last_period + step
    future_months.append(str(next_period))

    last_window = np.append(last_window[1:], next_pred)

# 6. Plot
plt.figure(figsize=(12, 6))
plt.plot(india["year_month"], india["age_0_5"], "o-", label="Actual 0-5 (India)", linewidth=2)

test_start = train_size + window_size
test_months = india["year_month"].iloc[test_start:]
if len(test_months) == len(y_pred):
    plt.plot(test_months, y_pred, "x-", label="Predicted (test)", linewidth=2, color="orange")

plt.plot(future_months, future_forecasts, "s-", label="Forecast (next 6m)", linewidth=2.5, color="green")

plt.xticks(rotation=45)
plt.xlabel("Year-Month")
plt.ylabel("0-5 Aadhaar Enrolments (India total)")
plt.title(f"India-level 0-5 Aadhaar Forecast (MAPE: {mape:.1f}%)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plot_path = os.path.join(BASE_DIR, "India_0_5_forecast.png")
plt.savefig(plot_path, dpi=200, bbox_inches="tight")
print("✓ Saved plot:", plot_path)
print("=== FORECASTING COMPLETE ===")
