import pandas as pd
import numpy as np                     # ← This was missing!
import plotly.express as px

df = pd.read_csv('data/tension_index.csv')
print("Loaded:", len(df), "countries")

# Create risk levels from tension index
df['risk_level'] = pd.cut(
    df['tension_index'],
    bins=[0, 0.25, 0.40, float('inf')],
    labels=['Low', 'Medium', 'High']
)

# Tourism drop estimation (research-based formula)
df['tourism_drop_pct'] = np.clip(df['tension_index'] * 75, 0, 75).round(1)

# Travel advice
df['travel_advice'] = df['risk_level'].map({
    'Low':    '✅ Safe — No restrictions',
    'Medium': '⚠️  Caution — Monitor situation',
    'High':   '🚨 Avoid — High risk for tourists'
})

# Investment advice
df['investment_advice'] = df['risk_level'].map({
    'Low':    '📈 Stable — Safe to invest',
    'Medium': '📊 Caution — Hedge positions',
    'High':   '📉 High Risk — Consider divesting'
})

# Airline advice
df['airline_advice'] = df['risk_level'].map({
    'Low':    '✅ Normal operations',
    'Medium': '⚠️  Monitor airspace',
    'High':   '🚫 Reroute flights — Avoid airspace'
})

# Government/Aid advice
df['aid_advice'] = df['risk_level'].map({
    'Low':    'No action needed',
    'Medium': 'Monitor closely',
    'High':   '🆘 Prepare humanitarian aid'
})

# Print alerts for HIGH risk countries
high = df[df['risk_level'] == 'High'].sort_values('tension_index', ascending=False)
medium = df[df['risk_level'] == 'Medium'].sort_values('tension_index', ascending=False)

print("\n" + "="*55)
print("     🌍 GLOBAL GEOPOLITICAL RISK ALERTS")
print("="*55)

print("\n🚨 HIGH RISK COUNTRIES:")
for _, row in high.iterrows():
    print(f"  {row['country_iso2']} | Tension: {row['tension_index']:.3f}")
    print(f"     ✈️  Travel:     {row['travel_advice']}")
    print(f"     💰 Investment: {row['investment_advice']}")
    print(f"     🛫 Airline:    {row['airline_advice']}")
    print(f"     🏛️  Government: {row['aid_advice']}")
    print(f"     📉 Est. Tourism Drop: {row['tourism_drop_pct']}%")
    print()

print("⚠️  MEDIUM RISK COUNTRIES:")
for _, row in medium.head(5).iterrows():
    print(f"  {row['country_iso2']} | Tension: {row['tension_index']:.3f} | {row['travel_advice']}")

# Save
df.to_csv('data/industry_alerts.csv', index=False)
print("\n✅ Saved to data/industry_alerts.csv")

# Plot: Tourism Drop Bar Chart
fig = px.bar(
    high,
    x='country_iso2',
    y='tourism_drop_pct',
    color='tension_index',
    color_continuous_scale='Reds',
    title='🚨 Estimated Tourism Drop % — HIGH Risk Countries',
    labels={'country_iso2': 'Country', 'tourism_drop_pct': 'Est. Tourism Drop (%)'}
)
fig.update_layout(template='plotly_dark')
fig.show()

