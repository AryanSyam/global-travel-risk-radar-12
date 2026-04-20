import pandas as pd
import numpy as np
import sqlite3
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime

conn = sqlite3.connect('data/global_tension.db')
df_gdelt = pd.read_sql('SELECT * FROM gdelt', conn)
conn.close()

print("GDELT loaded:", len(df_gdelt), "rows")
print(df_gdelt.head())

# Add today's date since GDELT file has no date column
df_gdelt['date'] = datetime.today().strftime('%Y-%m-%d')
df_gdelt['date'] = pd.to_datetime(df_gdelt['date'])

# Group by country
df_daily = df_gdelt.groupby('country_iso2').agg(
    event_count=('EventID', 'count'),
    avg_goldstein=('GoldsteinScale', 'mean'),
    avg_tone=('AvgTone', 'mean')
).reset_index()

print("\nCountry summary:")
print(df_daily.sort_values('event_count', ascending=False).head(15))

# Tension index
df_daily['conflict_score'] = -df_daily['avg_goldstein']  # Higher = more conflict
scaler = MinMaxScaler()
features = scaler.fit_transform(df_daily[['conflict_score', 'event_count', 'avg_tone']])
df_daily['tension_index'] = (0.4 * features[:, 0] + 0.3 * features[:, 1] + 0.3 * (1 - (features[:, 2] + 1) / 2))
df_daily['tension_index'] = df_daily['tension_index'].round(4)

df_daily = df_daily.sort_values('tension_index', ascending=False)
df_daily.to_csv('data/tension_index.csv', index=False)

print("\n===== TENSION INDEX (Top 20 Countries) =====")
print(df_daily[['country_iso2', 'event_count', 'avg_goldstein', 'tension_index']].head(20).to_string())
print("\nSaved to data/tension_index.csv ✅")
