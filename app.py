import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pycountry
import datetime

st.set_page_config(
    page_title="Global Travel Risk Radar",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #070B14;
    color: #E2E8F0;
}

#MainMenu, footer, header { visibility: hidden; }

.block-container {
    padding: 1rem 2rem 2rem 2rem !important;
    max-width: 100% !important;
}

.header-banner {
    background: linear-gradient(135deg, #0D1117 0%, #0F1923 50%, #0D1117 100%);
    border: 1px solid #1E3A5F;
    border-radius: 12px;
    padding: 1.2rem 2rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
}

.header-banner::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #00D4FF, #FF3366, #00D4FF, transparent);
}

.header-title {
    font-size: 1.6rem;
    font-weight: 700;
    background: linear-gradient(90deg, #00D4FF, #7B8FFF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

.header-sub {
    font-size: 0.75rem;
    color: #64748B;
    font-family: 'JetBrains Mono', monospace;
    margin-top: 0.3rem;
}

.live-badge {
    background: #FF3366;
    color: white;
    font-size: 0.65rem;
    font-weight: 700;
    padding: 0.25rem 0.6rem;
    border-radius: 20px;
    letter-spacing: 0.1em;
    animation: pulse 2s infinite;
    font-family: 'JetBrains Mono', monospace;
}

@keyframes pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 8px #FF3366; }
    50% { opacity: 0.7; box-shadow: 0 0 20px #FF3366; }
}

.kpi-card {
    background: #0D1117;
    border: 1px solid #1E2D3D;
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s;
}

.kpi-card:hover { border-color: #00D4FF; }

.kpi-card::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 2px;
}

.kpi-high::after { background: linear-gradient(90deg, #FF3366, transparent); }
.kpi-med::after  { background: linear-gradient(90deg, #FF8C00, transparent); }
.kpi-low::after  { background: linear-gradient(90deg, #00FF88, transparent); }
.kpi-avg::after  { background: linear-gradient(90deg, #00D4FF, transparent); }

.kpi-label {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #64748B;
    font-family: 'JetBrains Mono', monospace;
    margin-bottom: 0.4rem;
}

.kpi-value {
    font-size: 2rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
    line-height: 1;
}

.kpi-sub {
    font-size: 0.7rem;
    color: #475569;
    margin-top: 0.3rem;
}

.val-high { color: #FF3366; }
.val-med { color: #FF8C00; }
.val-low { color: #00FF88; }
.val-avg { color: #00D4FF; }

.section-label {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    color: #00D4FF;
    font-family: 'JetBrains Mono', monospace;
    padding: 0.4rem 0;
    border-bottom: 1px solid #1E2D3D;
    margin-bottom: 0.8rem;
}

.alert-card {
    background: #0D1117;
    border-left: 3px solid;
    border-radius: 0 8px 8px 0;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    border-top: 1px solid #1E2D3D;
    border-right: 1px solid #1E2D3D;
    border-bottom: 1px solid #1E2D3D;
}

.alert-high { border-left-color: #FF3366; }
.alert-med { border-left-color: #FF8C00; }
.alert-low { border-left-color: #00FF88; }

.alert-country {
    font-size: 0.8rem;
    font-weight: 600;
    color: #E2E8F0;
    font-family: 'JetBrains Mono', monospace;
}

.alert-meta {
    font-size: 0.65rem;
    color: #64748B;
    margin-top: 0.15rem;
}

.badge {
    display: inline-block;
    padding: 0.2rem 0.6rem;
    border-radius: 20px;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    font-family: 'JetBrains Mono', monospace;
}

.badge-high {
    background: rgba(255, 51, 102, 0.15);
    color: #FF3366;
    border: 1px solid rgba(255, 51, 102, 0.3);
}

.badge-med {
    background: rgba(255, 140, 0, 0.15);
    color: #FF8C00;
    border: 1px solid rgba(255, 140, 0, 0.3);
}

.badge-low {
    background: rgba(0, 255, 136, 0.15);
    color: #00FF88;
    border: 1px solid rgba(0, 255, 136, 0.3);
}

.insight-row {
    display: flex;
    align-items: flex-start;
    gap: 0.6rem;
    padding: 0.6rem 0;
    border-bottom: 1px solid #1A2332;
}

.insight-icon {
    font-size: 1.1rem;
    margin-top: 0.1rem;
}

.insight-text {
    font-size: 0.78rem;
    color: #94A3B8;
    line-height: 1.5;
}

.insight-text strong { color: #E2E8F0; }

div[data-testid="stDataFrame"] {
    border: 1px solid #1E2D3D !important;
    border-radius: 8px;
    overflow: hidden;
}

div[data-baseweb="select"] > div {
    background-color: #0D1117 !important;
    border-color: #1E3A5F !important;
    color: #E2E8F0 !important;
}

button[data-baseweb="tab"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.08em !important;
    color: #64748B !important;
}

button[aria-selected="true"][data-baseweb="tab"] {
    color: #00D4FF !important;
    border-bottom-color: #00D4FF !important;
}

::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #070B14; }
::-webkit-scrollbar-thumb { background: #1E3A5F; border-radius: 2px; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_csv('data/industry_alerts.csv')
    
    def get_iso3_fallback(code):
        """Always return ISO-3 code or fallback - NO DROPS!"""
        if pd.isna(code):
            return None
        try:
            return pycountry.countries.get(alpha_2=code).alpha_3
        except:
            # Fallback for edge cases - still plots on map!
            return code + 'XX' if code else None
    
    def to_name(code):
        try:
            return pycountry.countries.get(alpha_2=code).name
        except:
            return str(code)
    
    df['iso3'] = df['country_iso2'].apply(get_iso3_fallback)
    df['country_name'] = df['country_iso2'].apply(to_name)
    
    print(f"✅ Loaded {len(df)} total countries")  # Debug line
    print(f"✅ Countries with valid ISO-3: {df['iso3'].notna().sum()}")  # Debug line
    
    return df

df = load_data()
df_map = df.copy()  

high_count = len(df[df["risk_level"] == "High"])
med_count = len(df[df["risk_level"] == "Medium"])
low_count = len(df[df["risk_level"] == "Low"])
avg_tension = df["tension_index"].mean()
top_country = df.sort_values("tension_index", ascending=False).iloc[0]["country_name"]

now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
st.markdown(f"""
<div class="header-banner">
    <div>
        <div class="header-title">🌐 Global Travel Risk Radar</div>
        <div class="header-sub">ACLED + GDELT · Aryan Syam · TY BSc Data Science · {now}</div>
    </div>
    <div style="display:flex; gap:0.8rem; align-items:center;">
        <div style="font-family:'JetBrains Mono', monospace; font-size:0.7rem; color:#475569;">
            {len(df)} COUNTRIES MONITORED
        </div>
        <span class="live-badge">⬤ LIVE</span>
    </div>
</div>
""", unsafe_allow_html=True)

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.markdown(f"""
    <div class="kpi-card kpi-high">
        <div class="kpi-label">🚨 Critical / High Risk</div>
        <div class="kpi-value val-high">{high_count}</div>
        <div class="kpi-sub">Countries — Avoid Travel</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card kpi-med">
        <div class="kpi-label">⚠️ Medium Risk</div>
        <div class="kpi-value val-med">{med_count}</div>
        <div class="kpi-sub">Countries — Caution Advised</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card kpi-low">
        <div class="kpi-label">✅ Low Risk</div>
        <div class="kpi-value val-low">{low_count}</div>
        <div class="kpi-sub">Countries — Safe to Travel</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card kpi-avg">
        <div class="kpi-label">📊 Avg Tension Index</div>
        <div class="kpi-value val-avg">{avg_tension:.3f}</div>
        <div class="kpi-sub">Global weighted average</div>
    </div>
    """, unsafe_allow_html=True)

with k5:
    st.markdown(f"""
    <div class="kpi-card kpi-high">
        <div class="kpi-label">🔥 Highest Risk Nation</div>
        <div class="kpi-value val-high" style="font-size:1.2rem;">{top_country}</div>
        <div class="kpi-sub">Top tension score today</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️  GLOBAL MAP",
    "📡  COUNTRY INTELLIGENCE",
    "✈️  ROUTE SAFETY",
    "📋  FULL DATASET"
])

with tab1:
    map_col, side_col = st.columns([3, 1])

    with map_col:
        st.markdown('<div class="section-label">// GLOBAL TENSION CHOROPLETH</div>', unsafe_allow_html=True)

        fig_map = px.choropleth(
            df_map,
            locations="iso3",
            locationmode="ISO-3",
            color="tension_index",
            hover_name="country_name",
            hover_data={
                "tension_index":":.4f",
                "risk_level":True,
                "iso3":True,
                "country_name":False
            },
            color_continuous_scale=[
                [0.0, "#0A1628"],
                [0.3, "#1A3A6B"],
                [0.5, "#FF8C00"],
                [0.75, "#FF3366"],
                [1.0, "#FF0055"]
            ]
        )

        fig_map.update_layout(
            geo=dict(
                showframe=False,
                showcoastlines=True,
                coastlinecolor="#1E3A5F",
                showland=True,
                landcolor="#0D1117",
                showocean=True,
                oceancolor="#070B14",
                showlakes=False,
                showcountries=True,
                countrycolor="#1E2D3D",
                projection_type="natural earth",
                bgcolor="#070B14"
            ),
            paper_bgcolor="#070B14",
            plot_bgcolor="#070B14",
            height=520,
            margin=dict(l=0, r=0, t=10, b=0),
            coloraxis_colorbar=dict(
                title="Tension",
                tickfont=dict(color="#64748B", size=10, family="JetBrains Mono"),
                title_font=dict(color="#64748B", size=10),
                bgcolor="#0D1117",
                bordercolor="#1E2D3D",
                thickness=10,
                len=0.6
            )
        )

        st.plotly_chart(fig_map, use_container_width=True)

        bc1, bc2 = st.columns(2)

        with bc1:
            st.markdown('<div class="section-label">// TOP 10 HIGHEST TENSION NATIONS</div>', unsafe_allow_html=True)

            top10 = df.sort_values("tension_index", ascending=False).head(10)

            fig_bar = px.bar(
                top10,
                x="tension_index",
                y="country_name",
                orientation="h",
                color="tension_index",
                color_continuous_scale=[[0, "#FF8C00"], [1, "#FF3366"]],
                labels={"country_name": "", "tension_index": "Tension Index"}
            )

            fig_bar.update_layout(
                paper_bgcolor="#0D1117",
                plot_bgcolor="#0D1117",
                height=300,
                margin=dict(l=0, r=10, t=10, b=0),
                showlegend=False,
                coloraxis_showscale=False,
                xaxis=dict(
                    gridcolor="#1E2D3D",
                    tickfont=dict(color="#64748B", size=10)
                ),
                yaxis=dict(
                    categoryorder="total ascending",
                    tickfont=dict(color="#94A3B8", size=10)
                )
            )

            fig_bar.update_traces(marker_line_width=0)
            st.plotly_chart(fig_bar, use_container_width=True)

        with bc2:
            st.markdown('<div class="section-label">// RISK DISTRIBUTION</div>', unsafe_allow_html=True)

            risk_df = df["risk_level"].value_counts().reset_index()
            risk_df.columns = ["Risk Level", "Count"]

            color_map = {"High": "#FF3366", "Medium": "#FF8C00", "Low": "#00FF88"}
            pie_colors = [color_map.get(level, "#00D4FF") for level in risk_df["Risk Level"]]

            fig_pie = go.Figure(go.Pie(
                labels=risk_df["Risk Level"],
                values=risk_df["Count"],
                hole=0.65,
                marker=dict(colors=pie_colors, line=dict(color="#070B14", width=3)),
                textinfo="label+percent",
                textfont=dict(color="#E2E8F0", size=11, family="JetBrains Mono"),
                showlegend=False
            ))

            fig_pie.add_annotation(
                text=f"<b>{len(df)}</b><br><span style='font-size:10px'>TOTAL</span>",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(color="#00D4FF", size=16, family="JetBrains Mono"),
                align="center"
            )

            fig_pie.update_layout(
                paper_bgcolor="#0D1117",
                plot_bgcolor="#0D1117",
                height=300,
                margin=dict(l=0, r=0, t=10, b=0)
            )

            st.plotly_chart(fig_pie, use_container_width=True)

    with side_col:
        st.markdown('<div class="section-label">// CRITICAL ALERTS FEED</div>', unsafe_allow_html=True)

        for _, row in df[df["risk_level"] == "High"].sort_values("tension_index", ascending=False).head(12).iterrows():
            st.markdown(
                f'<div class="alert-card alert-high"><div class="alert-country">{row["country_name"]} &nbsp; <span class="badge badge-high">HIGH</span></div><div class="alert-meta">ISO2: {row["country_iso2"]} · ISO3: {row["iso3"]} · Tension: {row["tension_index"]:.4f} · Tourism drop: {row["tourism_drop_pct"]}%</div></div>',
                unsafe_allow_html=True
            )

        for _, row in df[df["risk_level"] == "Medium"].sort_values("tension_index", ascending=False).head(4).iterrows():
            st.markdown(
                f'<div class="alert-card alert-med"><div class="alert-country">{row["country_name"]} &nbsp; <span class="badge badge-med">MED</span></div><div class="alert-meta">ISO2: {row["country_iso2"]} · ISO3: {row["iso3"]} · Tension: {row["tension_index"]:.4f} · Tourism drop: {row["tourism_drop_pct"]}%</div></div>',
                unsafe_allow_html=True
            )

with tab2:
    st.markdown('<div class="section-label">// SELECT COUNTRY FOR FULL INTELLIGENCE BRIEFING</div>', unsafe_allow_html=True)

    country_list = df.sort_values("tension_index", ascending=False)["country_name"].tolist()
    selected = st.selectbox("", country_list, label_visibility="collapsed")
    row = df[df["country_name"] == selected].iloc[0]
    risk_class = str(row["risk_level"]).lower()

    m1, m2, m3, m4 = st.columns(4)

    metrics = [
        ("TENSION INDEX", f"{row['tension_index']:.4f}", "kpi-avg", "val-avg"),
        ("RISK LEVEL", row["risk_level"], f"kpi-{risk_class}", f"val-{risk_class}"),
        ("TOURISM IMPACT", f"-{row['tourism_drop_pct']}%", "kpi-high", "val-high"),
        ("COUNTRY CODES", f"{row['country_iso2']} / {row['iso3']}", "kpi-med", "val-med"),
    ]

    for col, (label, val, card_cls, val_cls) in zip([m1, m2, m3, m4], metrics):
        with col:
            st.markdown(
                f'<div class="kpi-card {card_cls}"><div class="kpi-label">{label}</div><div class="kpi-value {val_cls}" style="font-size:1.5rem;">{val}</div></div>',
                unsafe_allow_html=True
            )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    ia1, ia2 = st.columns(2)

    with ia1:
        st.markdown('<div class="section-label">// INDUSTRY ADVISORIES</div>', unsafe_allow_html=True)

        for icon, label, key in [
            ("✈️", "Travel Agencies", "travel_advice"),
            ("💰", "Investment Firms", "investment_advice"),
            ("🛫", "Airlines", "airline_advice"),
            ("🏛️", "Government & Aid", "aid_advice")
        ]:
            st.markdown(
                f'<div class="insight-row"><div class="insight-icon">{icon}</div><div class="insight-text"><strong>{label}:</strong> {row[key]}</div></div>',
                unsafe_allow_html=True
            )

    with ia2:
        st.markdown('<div class="section-label">// TENSION RANK VS ALL COUNTRIES</div>', unsafe_allow_html=True)

        df_sorted = df.sort_values("tension_index", ascending=False).reset_index(drop=True)
        rank = df_sorted[df_sorted["country_name"] == selected].index[0] + 1
        total = len(df_sorted)
        percentile = round((1 - rank / total) * 100, 1)

        colors = ["#FF3366" if c == selected else "#1E3A5F" for c in df_sorted["country_name"]]

        fig_rank = go.Figure(go.Bar(
            x=df_sorted["country_name"],
            y=df_sorted["tension_index"],
            marker_color=colors,
            marker_line_width=0,
            hovertemplate="%{x}<br>Tension: %{y:.4f}<extra></extra>"
        ))

        fig_rank.add_annotation(
            x=selected,
            y=row["tension_index"],
            text=f"#{rank}",
            showarrow=True,
            arrowhead=2,
            font=dict(color="#FF3366", size=12, family="JetBrains Mono"),
            arrowcolor="#FF3366",
            bgcolor="#0D1117",
            bordercolor="#FF3366",
            borderwidth=1,
            ay=-40
        )

        fig_rank.update_layout(
            paper_bgcolor="#0D1117",
            plot_bgcolor="#0D1117",
            height=280,
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(showticklabels=False, gridcolor="#1E2D3D"),
            yaxis=dict(gridcolor="#1E2D3D", tickfont=dict(color="#64748B", size=9))
        )

        st.plotly_chart(fig_rank, use_container_width=True)

        st.markdown(
            f'<div style="text-align:center;font-family:JetBrains Mono, monospace;font-size:0.75rem;color:#64748B;">Ranked <span style="color:#FF3366;font-weight:700;">#{rank}</span> of {total} · Higher tension than <span style="color:#00D4FF">{percentile}%</span> of nations</div>',
            unsafe_allow_html=True
        )

with tab3:
    st.markdown('<div class="section-label">// TRAVEL ROUTE RISK ASSESSMENT</div>', unsafe_allow_html=True)

    country_list_r = df.sort_values("tension_index", ascending=False)["country_name"].tolist()

    r1, r2 = st.columns(2)
    with r1:
        origin = st.selectbox("🛫 Origin Country", country_list_r, key="origin")
    with r2:
        destination = st.selectbox("🛬 Destination Country", [c for c in country_list_r if c != origin], key="dest")

    if st.button("🔍 ANALYSE ROUTE RISK", use_container_width=True):
        o_row = df[df["country_name"] == origin].iloc[0]
        d_row = df[df["country_name"] == destination].iloc[0]
        route_score = round((o_row["tension_index"] + d_row["tension_index"]) / 2, 4)

        if route_score > 0.6:
            route_risk, route_color, route_badge = "HIGH", "#FF3366", "badge-high"
            advice = "⚠️ This route passes through or between high-tension zones. Non-essential travel strongly discouraged."
        elif route_score > 0.35:
            route_risk, route_color, route_badge = "MEDIUM", "#FF8C00", "badge-med"
            advice = "🟡 Moderate risk route. Monitor advisories, register with embassy and carry emergency contacts."
        else:
            route_risk, route_color, route_badge = "LOW", "#00FF88", "badge-low"
            advice = "✅ Relatively safe route. Standard travel precautions apply. Stay updated on local news."

        def rc(risk):
            if risk == "High":
                return "#FF3366"
            elif risk == "Medium":
                return "#FF8C00"
            return "#00FF88"

        rr1, rr2, rr3 = st.columns(3)

        with rr1:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">ORIGIN: {origin}</div><div class="kpi-value" style="color:{rc(o_row["risk_level"])};font-size:1.3rem;">{o_row["tension_index"]:.4f}</div><div class="kpi-sub">Risk: {o_row["risk_level"]} · {o_row["country_iso2"]}/{o_row["iso3"]}</div></div>',
                unsafe_allow_html=True
            )

        with rr2:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">⚡ ROUTE RISK SCORE</div><div class="kpi-value" style="color:{route_color};font-size:1.6rem;">{route_score:.4f}</div><div class="kpi-sub"><span class="badge {route_badge}">{route_risk}</span></div></div>',
                unsafe_allow_html=True
            )

        with rr3:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">DESTINATION: {destination}</div><div class="kpi-value" style="color:{rc(d_row["risk_level"])};font-size:1.3rem;">{d_row["tension_index"]:.4f}</div><div class="kpi-sub">Risk: {d_row["risk_level"]} · {d_row["country_iso2"]}/{d_row["iso3"]}</div></div>',
                unsafe_allow_html=True
            )

        st.markdown(
            f'<div style="margin-top:0.8rem;background:#0D1117;border:1px solid {route_color}33;border-left:3px solid {route_color};border-radius:0 8px 8px 0;padding:1rem 1.2rem;font-size:0.85rem;color:#94A3B8;">{advice}</div>',
            unsafe_allow_html=True
        )

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        st.markdown('<div class="section-label">// COMPARATIVE INDUSTRY ADVISORIES</div>', unsafe_allow_html=True)

        ca1, ca2 = st.columns(2)

        with ca1:
            st.markdown(
                f'<div style="font-size:0.75rem;color:#64748B;font-family:JetBrains Mono, monospace;margin-bottom:0.5rem;">ORIGIN — {origin} ({o_row["country_iso2"]}/{o_row["iso3"]})</div>',
                unsafe_allow_html=True
            )
            for icon, label, key in [("✈️", "Travel", "travel_advice"), ("💰", "Investment", "investment_advice"), ("🛫", "Airlines", "airline_advice")]:
                st.markdown(
                    f'<div class="insight-row"><div class="insight-icon">{icon}</div><div class="insight-text"><strong>{label}:</strong> {o_row[key]}</div></div>',
                    unsafe_allow_html=True
                )

        with ca2:
            st.markdown(
                f'<div style="font-size:0.75rem;color:#64748B;font-family:JetBrains Mono, monospace;margin-bottom:0.5rem;">DESTINATION — {destination} ({d_row["country_iso2"]}/{d_row["iso3"]})</div>',
                unsafe_allow_html=True
            )
            for icon, label, key in [("✈️", "Travel", "travel_advice"), ("💰", "Investment", "investment_advice"), ("🛫", "Airlines", "airline_advice")]:
                st.markdown(
                    f'<div class="insight-row"><div class="insight-icon">{icon}</div><div class="insight-text"><strong>{label}:</strong> {d_row[key]}</div></div>',
                    unsafe_allow_html=True
                )

with tab4:
    st.markdown('<div class="section-label">// FULL COUNTRY INTELLIGENCE DATABASE</div>', unsafe_allow_html=True)

    fc1, fc2 = st.columns([1, 3])

    with fc1:
        filter_risk = st.selectbox("Filter by Risk Level:", ["All", "High", "Medium", "Low"])

    with fc2:
        search_country = st.text_input("Search country name:", placeholder="e.g. India, China, Iran...")

    df_show = df if filter_risk == "All" else df[df["risk_level"] == filter_risk]

    if search_country:
        df_show = df_show[df_show["country_name"].str.lower().str.contains(search_country.lower(), na=False)]

    st.dataframe(
        df_show[[
            "country_name",
            "country_iso2",
            "iso3",
            "tension_index",
            "risk_level",
            "tourism_drop_pct",
            "travel_advice",
            "investment_advice",
            "airline_advice",
            "aid_advice"
        ]].sort_values("tension_index", ascending=False).reset_index(drop=True),
        use_container_width=True,
        height=500,
        column_config={
            "country_name": st.column_config.TextColumn("Country Name"),
            "country_iso2": st.column_config.TextColumn("ISO2"),
            "iso3": st.column_config.TextColumn("ISO3"),
            "tension_index": st.column_config.ProgressColumn("Tension Index", min_value=0, max_value=1, format="%.4f"),
            "risk_level": st.column_config.TextColumn("Risk Level"),
            "tourism_drop_pct": st.column_config.NumberColumn("Tourism Drop %", format="%d%%"),
            "travel_advice": st.column_config.TextColumn("Travel Advisory"),
            "investment_advice": st.column_config.TextColumn("Investment Advisory"),
            "airline_advice": st.column_config.TextColumn("Airline Advisory"),
            "aid_advice": st.column_config.TextColumn("Aid Advisory"),
        }
    )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">// COUNTRY CODE REFERENCE TABLE</div>', unsafe_allow_html=True)

    code_search = st.text_input("Search code or country:", placeholder="e.g. IN, IND, India", key="code_search")

    code_table = df[["country_name", "country_iso2", "iso3"]].drop_duplicates().sort_values("country_name").reset_index(drop=True)

    if code_search:
        code_table = code_table[
            code_table["country_name"].str.lower().str.contains(code_search.lower(), na=False) |
            code_table["country_iso2"].str.lower().str.contains(code_search.lower(), na=False) |
            code_table["iso3"].fillna("").str.lower().str.contains(code_search.lower(), na=False)
        ]

    st.dataframe(
        code_table,
        use_container_width=True,
        height=350,
        column_config={
            "country_name": st.column_config.TextColumn("Full Country Name"),
            "country_iso2": st.column_config.TextColumn("2-Letter Code"),
            "iso3": st.column_config.TextColumn("3-Letter Code"),
        }
    )

st.markdown("""
<div style="margin-top:2rem;padding:1rem 0;border-top:1px solid #1E2D3D;
     text-align:center;font-family:'JetBrains Mono', monospace;font-size:0.65rem;color:#334155;">
    GLOBAL TRAVEL RISK RADAR &nbsp;·&nbsp; DATA: ACLED + GDELT APIs &nbsp;·&nbsp;
    Aryan Syam · 31013023036 · TY BSc Data Science &nbsp;·&nbsp; POWERED BY STREAMLIT + PLOTLY
</div>
""", unsafe_allow_html=True)