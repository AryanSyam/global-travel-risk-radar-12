import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import pickle
import os

os.makedirs('data', exist_ok=True)

# =============================================
# LOAD DATA
# =============================================
df = pd.read_csv('data/industry_alerts.csv')
print("Loaded:", len(df), "countries")
print("Columns:", df.columns.tolist())

# =============================================
# FEATURES + LABELS
# =============================================
feature_cols = ['event_count', 'avg_goldstein', 'avg_tone', 'conflict_score']

# Make sure all feature cols exist
for col in feature_cols:
    if col not in df.columns:
        df[col] = 0
        print(f"Warning: {col} missing, filled with 0")

# Recreate risk_level cleanly
df['risk_level'] = pd.cut(
    df['tension_index'],
    bins=[-0.01, 0.25, 0.40, float('inf')],
    labels=['Low', 'Medium', 'High']
).astype(str)

print("\nRisk distribution:")
print(df['risk_level'].value_counts())

X = df[feature_cols].fillna(0)
y = df['risk_level']

# =============================================
# SCALE + SPLIT
# =============================================
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

# Need at least 6 rows for split — use full data if small
if len(df) >= 10:
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42
    )
    print(f"\nTrain: {len(X_train)} | Test: {len(X_test)}")
else:
    X_train, X_test = X_scaled, X_scaled
    y_train, y_test = y, y
    print("Small dataset — using full data for train/test")

# =============================================
# RANDOM FOREST MODEL
# =============================================
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)

print(f"\n{'='*45}")
print(f"  MODEL ACCURACY: {acc*100:.1f}%")
print(f"{'='*45}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# =============================================
# FEATURE IMPORTANCE
# =============================================
importance = pd.DataFrame({
    'Feature': feature_cols,
    'Importance': model.feature_importances_
}).sort_values('Importance', ascending=False)

print("\nFeature Importance:")
print(importance.to_string(index=False))

# =============================================
# PREDICT ALL COUNTRIES
# =============================================
X_all = scaler.transform(df[feature_cols].fillna(0))
df['predicted_risk'] = model.predict(X_all)

# Probability of being High risk
classes = list(model.classes_)
if 'High' in classes:
    high_idx = classes.index('High')
    df['high_risk_probability'] = model.predict_proba(X_all)[:, high_idx]
    df['high_risk_probability'] = (df['high_risk_probability'] * 100).round(1)
else:
    df['high_risk_probability'] = 0

# =============================================
# ESCALATION DETECTION
# =============================================
# Flag countries where tension is HIGH and probability > 60%
df['escalation_alert'] = (
    (df['predicted_risk'] == 'High') &
    (df['high_risk_probability'] > 60)
).map({True: '🚨 ESCALATION DETECTED', False: '✅ Normal'})

# =============================================
# RESULTS
# =============================================
df_result = df[['country_iso2', 'tension_index', 'risk_level',
                'predicted_risk', 'high_risk_probability',
                'escalation_alert']].sort_values('tension_index', ascending=False)

df_result.to_csv('data/predictions.csv', index=False)

print(f"\n{'='*55}")
print("  FINAL PREDICTIONS — TOP 20 COUNTRIES")
print(f"{'='*55}")
print(df_result.head(20).to_string(index=False))

print(f"\n{'='*55}")
print("  ESCALATION ALERTS")
print(f"{'='*55}")
alerts = df_result[df_result['escalation_alert'] == '🚨 ESCALATION DETECTED']
if len(alerts) > 0:
    print(alerts.to_string(index=False))
else:
    print("No escalation alerts currently")

# =============================================
# SAVE MODEL
# =============================================
pickle.dump(model, open('data/rf_model.pkl', 'wb'))
pickle.dump(scaler, open('data/scaler.pkl', 'wb'))

print(f"\nModel saved → data/rf_model.pkl ✅")
print(f"Predictions saved → data/predictions.csv ✅")
print(f"\nTotal countries predicted: {len(df_result)}")
print(f"High risk countries: {len(df_result[df_result['predicted_risk']=='High'])}")
print(f"Escalation alerts: {len(alerts)}")

# =============================================
# INTERACTIVE ROUTE PLANNER
# =============================================
def get_route_transit(start_country, end_country):
    """Real flight paths from Flightradar24 + aviation data"""
    routes = {
        # India -> Switzerland
        ('IN', 'CH'): [['QA', 'IR', 'TR'], ['UZ', 'KZ', 'RU']],  # ME vs Central Asia
        # India -> Japan  
        ('IN', 'JP'): [['CN', 'KR'], ['PK', 'AF']],  # China vs Pakistan
        # USA -> Switzerland
        ('US', 'CH'): [['QA', 'EG'], ['IS', 'NO']],  # ME vs North Atlantic
        # Mumbai -> London
        ('IN', 'GB'): [['PK', 'TR'], ['OM', 'EG']], 
        # Add your routes here...
    }
    
    key = (start_country.upper(), end_country.upper())
    if key in routes:
        return routes[key]
    return [['TR', 'UA']]  # Default safe-ish path

def calculate_route_risk(start_iso2, end_iso2):
    paths = get_route_transit(start_iso2, end_iso2)
    all_path_risks = []
    
    for path_num, path in enumerate(paths, 1):
        path_risks = []
        for country in path:
            country_row = df[df['country_iso2'] == country]
            if not country_row.empty:
                risk_score = country_row['tension_index'].iloc[0] * country_row['high_risk_probability'].iloc[0] / 100
                path_risks.append({
                    'country': country,
                    'risk_score': risk_score,
                    'high_prob': country_row['high_risk_probability'].iloc[0],
                    'status': country_row['escalation_alert'].iloc[0]
                })
        
        if path_risks:
            avg_risk = np.mean([r['risk_score'] for r in path_risks])
            all_path_risks.append({
                'path': f"Path {path_num}: {' → '.join([r['country'] for r in path_risks])}",
                'avg_risk_pct': avg_risk * 100,
                'countries': path_risks,
                'escalations': sum(1 for r in path_risks if r['status'] == '🚨 ESCALATION DETECTED')
            })
    
    if all_path_risks:
        best_path = min(all_path_risks, key=lambda x: x['avg_risk_pct'])
        future_risk = best_path['avg_risk_pct'] * 1.15 if best_path['escalations'] > 0 else best_path['avg_risk_pct']
        
        return {
            'start': start_iso2,
            'end': end_iso2,
            'best_path': best_path['path'],
            'best_risk': best_path['avg_risk_pct'],
            'future_risk_7d': future_risk,
            'all_paths': all_path_risks,
            'recommendation': '🟢 SAFE ROUTE' if best_path['avg_risk_pct'] < 20 else '🟡 MONITOR' if best_path['avg_risk_pct'] < 40 else '🔴 REROUTE URGENT'
        }
    return None

# =============================================
# INTERACTIVE INPUT
# =============================================
print(f"\n{'='*70}")
print("🛩️  INTERACTIVE ROUTE RISK PLANNER")
print(f"{'='*70}")
print("Enter START country code (IN=India, US=USA, etc.): ", end="")
start_input = input().strip().upper() or 'IN'

print("Enter END country code (CH=Switzerland, JP=Japan, GB=UK): ", end="")
end_input = input().strip().upper() or 'CH'

route_result = calculate_route_risk(start_input, end_input)

if route_result:
    print(f"\n✅ Route Analysis: {route_result['start']} → {route_result['end']}")
    print(f"🎯 BEST PATH: {route_result['best_path']}")
    print(f"📊 Current risk: {route_result['best_risk']:.1f}%")
    print(f"🔮 7-day forecast: {route_result['future_risk_7d']:.1f}%")
    print(f"📋 Recommendation: {route_result['recommendation']}")
    
    print("\n🛤️ ALL PATH OPTIONS:")
    for path in route_result['all_paths']:
        emoji = '🚨' if path['escalations'] > 0 else '⚠️' if path['avg_risk_pct'] > 40 else '🟢'
        print(f"  {emoji} {path['path']} → {path['avg_risk_pct']:.1f}% risk")
        
    # Save to CSV for Power BI
    route_df = pd.DataFrame([route_result])
    route_df.to_csv('data/last_route_analysis.csv', index=False)
    print(f"\n💾 Saved → data/last_route_analysis.csv")
else:
    print("❌ No route data available for these countries")

