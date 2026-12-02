import requests
import pandas as pd

url = 'https://api.open-meteo.com/v1/forecast?'
params = {"latitude":17.407321, "longitude":78.337817, "hourly":"temperature_2m"}

resp = requests.get(url, params=params, timeout=10)
data = resp.json()
# print(data)

df = pd.DataFrame(data["hourly"])
df["time"] = pd.to_datetime(df["time"])
df["latitude"] = data["latitude"]
df["longitude"] = data["longitude"]
df["temp_unit"] = data["hourly_units"]["temperature_2m"]

df = df.rename(columns={"temperature_2m": "temperature_c"})

df.to_csv("../../data/hyd_temp.csv", index=False)
print(df.head())
print(df.shape)