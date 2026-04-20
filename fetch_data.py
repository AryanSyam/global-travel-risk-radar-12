import requests
import pandas as pd
import sqlite3
import os
from dotenv import load_dotenv

load_dotenv('europe_tension.env')
EMAIL = os.getenv('EMAIL')
PASSWORD = os.getenv('PASSWORD')

os.makedirs('data', exist_ok=True)


def get_acled_token():
    resp = requests.post(
        'https://acleddata.com/oauth/token',
        data={
            'username': EMAIL,
            'password': PASSWORD,
            'grant_type': 'password',
            'client_id': 'acled'
        },
        headers={'Content-Type': 'application/x-www-form-urlencoded'}
    )
    print("Token status:", resp.status_code)
    if resp.status_code == 200:
        return resp.json()['access_token']
    print("Token error:", resp.text)
    return None

token = get_acled_token()
df_acled = pd.DataFrame()

if token:
    headers = {'Authorization': f'Bearer {token}'}
    all_rows = []

    for page in range(1, 5):
        params = {
            'limit': '5000',
            'page': str(page),
            'order': 'timestamp|desc',
            '_format': 'json'
        }
        resp = requests.get(
            'https://acleddata.com/api/acled/read',
            params=params,
            headers=headers
        )
        result = resp.json()
        if result.get('status') == 200 and result.get('data'):
            all_rows.extend(result['data'])
            print(f"Page {page}: fetched {len(result['data'])} rows")
            if len(result['data']) < 5000:
                break
        else:
            print(f"Page {page}: no more data")
            break

    if all_rows:
        df_acled = pd.DataFrame(all_rows)
        df_acled['event_date'] = pd.to_datetime(df_acled['event_date'])
        df_acled['fatalities'] = pd.to_numeric(df_acled['fatalities'], errors='coerce').fillna(0)
        os.makedirs('data', exist_ok=True)
        df_acled.to_csv('data/acled_global.csv', index=False)
        print("ACLED total rows saved:", len(df_acled))
        print("Date range:", df_acled['event_date'].min(), "to", df_acled['event_date'].max())
        print("Top countries:", df_acled['country'].value_counts().head(8).to_dict())
    else:
        print("ACLED: No rows returned")

df_gdelt = pd.DataFrame()

try:
    last_update = requests.get(
        "http://data.gdeltproject.org/gdeltv2/lastupdate.txt"
    ).text.strip().split('\n')

    csv_url = last_update[0].split(' ')[-1]
    print("\nGDELT URL:", csv_url)

    df_raw = pd.read_csv(
        csv_url,
        sep='\t',
        header=None,
        low_memory=False,
        compression='zip'
    )
    df_raw.columns = [str(i) for i in range(len(df_raw.columns))]
    print("GDELT raw rows:", len(df_raw))

    df_gdelt = df_raw[['0', '53', '30', '34']].copy()
    df_gdelt.columns = ['EventID', 'country_iso2', 'GoldsteinScale', 'AvgTone']
    df_gdelt['country_iso2'] = df_gdelt['country_iso2'].astype(str).str.strip().str.upper()
    df_gdelt['GoldsteinScale'] = pd.to_numeric(df_gdelt['GoldsteinScale'], errors='coerce')
    df_gdelt['AvgTone'] = pd.to_numeric(df_gdelt['AvgTone'], errors='coerce')
    df_gdelt.dropna(subset=['GoldsteinScale', 'country_iso2'], inplace=True)
    df_gdelt = df_gdelt[df_gdelt['country_iso2'].str.len() == 2]
    df_gdelt = df_gdelt[~df_gdelt['country_iso2'].isin(['NA', 'NAN', ''])]

    df_gdelt.to_csv('data/gdelt_global.csv', index=False)
    print("GDELT rows saved:", len(df_gdelt))
    print("Top countries:", df_gdelt['country_iso2'].value_counts().head(10).to_dict())

except Exception as e:
    print("GDELT error:", e)
    df_gdelt = pd.DataFrame()


conn = sqlite3.connect('data/global_tension.db')

if not df_acled.empty:
    df_acled.to_sql('acled', conn, if_exists='replace', index=False)
    print("\nACLED saved to DB ✅")

if not df_gdelt.empty:
    df_gdelt.to_sql('gdelt', conn, if_exists='replace', index=False)
    print("GDELT saved to DB ✅")

conn.close()

print("\n========== DONE ==========")
print("ACLED rows:", len(df_acled))
print("GDELT rows:", len(df_gdelt))
print("DB saved at: data/global_tension.db")
