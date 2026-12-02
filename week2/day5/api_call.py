import pandas as pd
import requests


url = 'https://api.frankfurter.dev/v1/2026-11-01..2026-11-30'
params = {"base": "usd", "symbols": "INR,EUR,GBP"}

try:
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
except requests.exceptions.Timeout:
    raise SystemExit("Request timed out")
except requests.exceptions.HTTPError as e:
    raise SystemExit(f"Bad Status: {resp.status_code} - {e}")
except requests.exceptions.RequestException as e:
    raise SystemExit(f"Network problem: {e}")

data = resp.json()

print(data)

df = pd.DataFrame.from_dict(data["rates"], orient="index")
df.index_name = "date"
df = df.reset_index()
df["base"] = data["base"]

df.to_csv("../../data/usd_rates.csv", index=False)
print(df.head())