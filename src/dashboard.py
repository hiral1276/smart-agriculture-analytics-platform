import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings("ignore")

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Smart Agriculture Analytics",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# THEME STATE (Dark as default)
# =========================================================
if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

if "saved_scenarios" not in st.session_state:
    st.session_state.saved_scenarios = []

# =========================================================
# APPLY THEME CSS
# =========================================================
def apply_css(theme):
    if theme == "Dark":
        css = """
        <style>
        html, body, [class*="css"] {font-family: 'Segoe UI', system-ui, sans-serif;}
        .stApp {background-color: #0b1120;}
        [data-testid="stSidebar"] {background: #020617; border-right: 1px solid #1e293b;}
        [data-testid="stSidebar"] * {color: #e2e8f0 !important;}
        [data-testid="stSidebar"] .stRadio label {
            padding: 12px 16px !important; border-radius: 10px !important;
            margin-bottom: 4px !important; font-weight: 500 !important;
        }
        [data-testid="stSidebar"] .stRadio label:hover {background: rgba(255,255,255,0.06) !important;}
        h1, h2, h3, h4 {color: #f1f5f9 !important;}
        .stCaption {color: #94a3b8 !important;}
        .metric-card {
            background: #1e293b; border: 1px solid #334155; border-radius: 14px;
            padding: 22px 16px; text-align: center; transition: all 0.25s ease;
        }
        .metric-card:hover {border-color: #22c55e; transform: translateY(-2px);}
        .metric-label {font-size: 0.7rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 6px;}
        .metric-value {font-size: 1.7rem; font-weight: 700; color: #4ade80;}
        .insight-box {background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 16px 18px; margin-bottom: 10px;}
        .insight-title {font-size: 0.85rem; font-weight: 600; color: #f1f5f9; margin-bottom: 4px;}
        .insight-text {font-size: 0.82rem; color: #94a3b8; line-height: 1.45;}
        .pred-box {
            background: linear-gradient(135deg, #166534, #22c55e); border-radius: 14px;
            padding: 22px 24px; text-align: center; font-size: 1.4rem;
            font-weight: 600; color: white; margin-top: 20px;
            box-shadow: 0 8px 24px rgba(34, 197, 94, 0.25);
        }
        div[data-baseweb="slider"] div[role="slider"] {background-color: #22c55e !important; border-color: #22c55e !important;}
        div[data-baseweb="slider"] > div > div {background: #22c55e !important;}
        #MainMenu, footer, header {visibility: hidden;}
        </style>
        """
    else:
        # ========== IMPROVED LIGHT THEME ==========
        css = """
        <style>
        html, body, [class*="css"] {font-family: 'Segoe UI', system-ui, sans-serif;}
        .stApp {background-color: #f1f5f9;}
        [data-testid="stSidebar"] {background: #0f172a;}
        [data-testid="stSidebar"] * {color: #e2e8f0 !important;}
        [data-testid="stSidebar"] .stRadio label {
            padding: 12px 16px !important; border-radius: 10px !important;
            margin-bottom: 4px !important; font-weight: 500 !important;
        }
        [data-testid="stSidebar"] .stRadio label:hover {background: rgba(255,255,255,0.07) !important;}
        h1, h2, h3, h4 {color: #0f172a !important;}
        .stCaption {color: #64748b !important;}
        .metric-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 22px 16px;
            text-align: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 4px 12px rgba(0,0,0,0.03);
            transition: all 0.25s ease;
        }
        .metric-card:hover {
            border-color: #22c55e;
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(34, 197, 94, 0.12);
        }
        .metric-label {
            font-size: 0.7rem; font-weight: 600; color: #64748b;
            text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 6px;
        }
        .metric-value {font-size: 1.7rem; font-weight: 700; color: #16a34a;}
        .insight-box {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 10px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.03);
        }
        .insight-title {font-size: 0.85rem; font-weight: 600; color: #0f172a; margin-bottom: 4px;}
        .insight-text {font-size: 0.82rem; color: #475569; line-height: 1.45;}
        .pred-box {
            background: linear-gradient(135deg, #15803d, #22c55e);
            border-radius: 14px;
            padding: 22px 24px;
            text-align: center;
            font-size: 1.4rem;
            font-weight: 600;
            color: white;
            margin-top: 20px;
            box-shadow: 0 8px 24px rgba(34, 197, 94, 0.2);
        }
        div[data-baseweb="slider"] div[role="slider"] {background-color: #16a34a !important; border-color: #16a34a !important;}
        div[data-baseweb="slider"] > div > div {background: #16a34a !important;}
        #MainMenu, footer, header {visibility: hidden;}
        </style>
        """
    st.markdown(css, unsafe_allow_html=True)

apply_css(st.session_state.theme)

# =========================================================
# LOAD DATA
# =========================================================
@st.cache_data
def load_data():
    conn = sqlite3.connect("smart_agri.db")
    farms = pd.read_sql("SELECT * FROM Farms", conn)
    crops = pd.read_sql("SELECT * FROM Crops", conn)
    harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)
    conn.close()
    
    df = harvest.merge(farms, on="farm_id")
    df = df.merge(crops, on="crop_id")
    df["yield_per_acre"] = df["yield_tons"] / df["area_planted_acres"]
    return df

df = load_data()

# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown("### 🌾Smart Agriculture Analytics Platform")
    st.markdown("")
    
    theme_choice = st.radio(
        "Theme", ["Light", "Dark"],
        index=1 if st.session_state.theme == "Dark" else 0,
        horizontal=True,
        label_visibility="collapsed"
    )
    if theme_choice != st.session_state.theme:
        st.session_state.theme = theme_choice
        st.rerun()
    
    st.markdown("---")
    
    page = st.radio(
        "Menu",
        [
            "Dashboard Overview",
            "Yield Trends",
            "Weather & Soil Impact",
            "Yield Predictor",
            "Crop Performance"
        ],
        label_visibility="collapsed"
    )

# Chart colors based on theme
if st.session_state.theme == "Dark":
    chart_bg = "#0f172a"
    text_color = "#94a3b8"
    spine_color = "#334155"
    title_color = "#f1f5f9"
else:
    chart_bg = "#ffffff"
    text_color = "#475569"
    spine_color = "#e2e8f0"
    title_color = "#0f172a"

def metric_card(label, value, unit=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}{unit}</div>
    </div>
    """, unsafe_allow_html=True)

# =========================================================
# 1. DASHBOARD OVERVIEW
# =========================================================
if page == "Dashboard Overview":
    st.markdown("# Smart Agriculture Analytics")
    st.caption("Comprehensive overview of production performance, crop efficiency and environmental conditions.")
    
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Total Production", f"{df['yield_tons'].sum():,.0f}", " t")
    with c2: metric_card("Avg Yield / Acre", f"{df['yield_per_acre'].mean():.2f}", " t")
    with c3: metric_card("Active Farms", f"{df['farm_id'].nunique()}")
    with c4: metric_card("Crop Types", f"{df['crop_name'].nunique()}")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    top_crop = df.groupby("crop_name")["yield_tons"].mean().idxmax()
    top_yield = df.groupby("crop_name")["yield_tons"].mean().max()
    lowest_crop = df.groupby("crop_name")["yield_tons"].mean().idxmin()
    best_season = df.groupby("season")["yield_tons"].mean().idxmax()
    avg_rain = df["rainfall_mm"].mean()
    avg_temp = df["average_temperature_c"].mean()
    avg_ph = df["soil_ph"].mean()
    
    st.markdown("#### Key Insights")
    i1, i2, i3 = st.columns(3)
    with i1:
        st.markdown(f"""
        <div class="insight-box">
            <div class="insight-title">Highest Yielding Crop</div>
            <div class="insight-text"><b>{top_crop}</b> leads with an average yield of <b>{top_yield:.1f} tons</b>.</div>
        </div>
        """, unsafe_allow_html=True)
    with i2:
        st.markdown(f"""
        <div class="insight-box">
            <div class="insight-title">Best Performing Season</div>
            <div class="insight-text"><b>{best_season}</b> season consistently delivers higher average yields.</div>
        </div>
        """, unsafe_allow_html=True)
    with i3:
        st.markdown(f"""
        <div class="insight-box">
            <div class="insight-title">Climate Snapshot</div>
            <div class="insight-text">Rainfall: <b>{avg_rain:.0f} mm</b> | Temp: <b>{avg_temp:.1f}°C</b> | pH: <b>{avg_ph:.2f}</b></div>
        </div>
        """, unsafe_allow_html=True)
    
    st.info(f"**Note:** {lowest_crop} currently has the lowest average yield. Investigating soil and rainfall conditions may help improve performance.")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Top Crops by Average Yield")
        top = df.groupby("crop_name")["yield_tons"].mean().sort_values().tail(8)
        fig, ax = plt.subplots(figsize=(8, 4.5), facecolor=chart_bg)
        ax.set_facecolor(chart_bg)
        ax.barh(top.index, top.values, color="#22c55e", height=0.6)
        ax.set_xlabel("Avg Yield (tons)", color=text_color, fontsize=10)
        ax.tick_params(colors=text_color, labelsize=9)
        for s in ["top", "right"]: ax.spines[s].set_visible(False)
        ax.spines["left"].set_color(spine_color)
        ax.spines["bottom"].set_color(spine_color)
        plt.tight_layout()
        st.pyplot(fig)
        st.caption("Potato and Mustard show significantly higher average yields.")
    
    with col2:
        st.markdown("#### Yield Distribution")
        fig, ax = plt.subplots(figsize=(8, 4.5), facecolor=chart_bg)
        ax.set_facecolor(chart_bg)
        sns.histplot(df["yield_tons"], bins=30, color="#22c55e", ax=ax, kde=True)
        ax.set_xlabel("Yield (tons)", color=text_color, fontsize=10)
        ax.set_ylabel("Count", color=text_color, fontsize=10)
        ax.tick_params(colors=text_color, labelsize=9)
        for s in ["top", "right"]: ax.spines[s].set_visible(False)
        ax.spines["left"].set_color(spine_color)
        ax.spines["bottom"].set_color(spine_color)
        plt.tight_layout()
        st.pyplot(fig)
        st.caption("Most records fall between 50–200 tons, with high-yielding outliers.")

# =========================================================
# 2. YIELD TRENDS
# =========================================================
elif page == "Yield Trends":
    st.markdown("# Yield Trends Over Years")
    st.caption("Track how average crop productivity has changed from 2020 to 2024.")
    
    crop_list = ["All Crops"] + sorted(df["crop_name"].unique().tolist())
    selected = st.selectbox("Filter by Crop", crop_list)
    
    if selected == "All Crops":
        trend = df.groupby("year")["yield_tons"].mean().reset_index()
        title = "Overall Average Yield Trend"
    else:
        trend = df[df["crop_name"] == selected].groupby("year")["yield_tons"].mean().reset_index()
        title = f"Yield Trend — {selected}"
    
    fig, ax = plt.subplots(figsize=(11, 5), facecolor=chart_bg)
    ax.set_facecolor(chart_bg)
    ax.plot(trend["year"], trend["yield_tons"], color="#22c55e", lw=2.8, marker="o", ms=9, mfc="#4ade80")
    ax.fill_between(trend["year"], trend["yield_tons"], alpha=0.15, color="#22c55e")
    ax.set_xticks(trend["year"].astype(int))
    ax.set_xticklabels(trend["year"].astype(int))
    ax.set_xlabel("Year", color=text_color)
    ax.set_ylabel("Average Yield (tons)", color=text_color)
    ax.set_title(title, color=title_color, fontsize=14, pad=12)
    ax.tick_params(colors=text_color)
    ax.grid(True, alpha=0.2)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(spine_color)
    ax.spines["bottom"].set_color(spine_color)
    plt.tight_layout()
    st.pyplot(fig)
    
    if len(trend) > 1:
        change = trend["yield_tons"].iloc[-1] - trend["yield_tons"].iloc[0]
        pct_change = (change / trend["yield_tons"].iloc[0]) * 100
        direction = "increased" if change > 0 else "decreased"
        st.success(f"**Insight:** Average yield has **{direction} by {abs(change):.1f} tons ({abs(pct_change):.1f}%)** between {int(trend['year'].iloc[0])} and {int(trend['year'].iloc[-1])}.")
        if change > 0:
            st.info("This upward trend suggests improving farming practices or better environmental conditions.")
        else:
            st.warning("A declining trend may indicate weather stress or soil issues.")

# =========================================================
# 3. WEATHER & SOIL IMPACT
# =========================================================
elif page == "Weather & Soil Impact":
    st.markdown("# Weather & Soil Impact Analysis")
    st.caption("Explore how rainfall, temperature, soil pH and fertilizer influence crop yield.")
    
    factor_map = {
        "soil_ph": "Soil pH",
        "rainfall_mm": "Rainfall (mm)",
        "average_temperature_c": "Temperature (°C)",
        "fertilizer_used_kg": "Fertilizer (kg)"
    }
    
    factor = st.selectbox("Select Factor", list(factor_map.keys()), format_func=lambda x: factor_map[x])
    
    fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=chart_bg)
    ax.set_facecolor(chart_bg)
    
    sc = ax.scatter(df[factor], df["yield_tons"], c=df["yield_tons"],
                    cmap="plasma", alpha=0.65, s=28, edgecolors="none")
    
    mask = df[[factor, "yield_tons"]].dropna()
    z = np.polyfit(mask[factor], mask["yield_tons"], 1)
    p = np.poly1d(z)
    x_line = np.linspace(mask[factor].min(), mask[factor].max(), 100)
    ax.plot(x_line, p(x_line), color="#f87171", lw=2.2, ls="--", label="Trend Line")
    
    ax.set_xlabel(factor_map[factor], color=text_color)
    ax.set_ylabel("Yield (tons)", color=text_color)
    ax.set_title(f"Yield vs {factor_map[factor]}", color=title_color, fontsize=14)
    ax.tick_params(colors=text_color)
    ax.legend(facecolor=chart_bg, labelcolor=text_color)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(spine_color)
    ax.spines["bottom"].set_color(spine_color)
    plt.colorbar(sc, ax=ax)
    plt.tight_layout()
    st.pyplot(fig)
    
    corr_value = df[[factor, "yield_tons"]].corr().iloc[0, 1]
    strength = "strong" if abs(corr_value) > 0.5 else "moderate" if abs(corr_value) > 0.2 else "weak"
    direction = "positive" if corr_value > 0 else "negative"
    st.info(f"**Insight:** There is a **{strength} {direction} correlation ({corr_value:.2f})** between {factor_map[factor]} and yield.")
    
    st.markdown("#### Correlation Matrix")
    corr = df[["yield_tons", "rainfall_mm", "average_temperature_c", "soil_ph", "fertilizer_used_kg"]].corr()
    
    fig, ax = plt.subplots(figsize=(9, 7.2), facecolor=chart_bg)
    ax.set_facecolor(chart_bg)
    sns.heatmap(corr, annot=True, cmap="RdYlGn", center=0, fmt=".2f", square=True, ax=ax, annot_kws={"size": 11})
    ax.set_title("Feature Correlation with Yield", color=title_color, pad=14)
    plt.xticks(rotation=45, ha="right", color=text_color)
    plt.yticks(rotation=0, color=text_color)
    plt.tight_layout()
    plt.subplots_adjust(bottom=0.25)
    st.pyplot(fig)
    
    st.success("**Key Finding:** Fertilizer usage shows the strongest positive relationship with yield.")

# =========================================================
# 4. YIELD PREDICTOR
# =========================================================
elif page == "Yield Predictor":
    st.markdown("# Crop Yield Predictor")
    st.caption("Estimate expected yield and compare different scenarios side-by-side.")
    
    @st.cache_resource
    def train_model(data):
        model_df = data[["rainfall_mm", "average_temperature_c", "soil_ph",
                         "area_planted_acres", "fertilizer_used_kg",
                         "crop_name", "soil_type", "yield_tons"]].copy()
        encoded = pd.get_dummies(model_df, columns=["crop_name", "soil_type"], dtype=int)
        X = encoded.drop("yield_tons", axis=1)
        y = encoded["yield_tons"]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model = LinearRegression()
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        metrics = {
            "r2": r2_score(y_test, y_pred),
            "mae": mean_absolute_error(y_test, y_pred),
            "rmse": np.sqrt(mean_squared_error(y_test, y_pred))
        }
        return model, X.columns.tolist(), metrics
    
    model, feature_cols, metrics = train_model(df)
    
    m1, m2, m3 = st.columns(3)
    with m1: metric_card("Model R²", f"{metrics['r2']:.3f}")
    with m2: metric_card("MAE", f"{metrics['mae']:.1f}", " t")
    with m3: metric_card("RMSE", f"{metrics['rmse']:.1f}", " t")
    
    st.info(f"**Model Interpretation:** R² of **{metrics['r2']:.3f}** means the model explains **{metrics['r2']*100:.1f}%** of yield variation. "
            f"MAE of **{metrics['mae']:.1f} tons** is the average prediction error.")
    
    st.markdown("### Input Parameters")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Weather & Soil**")
        rainfall = st.slider("Rainfall (mm)", 300, 1400, 750, 10)
        temperature = st.slider("Temperature (°C)", 15.0, 35.0, 25.0, 0.5)
        soil_ph = st.slider("Soil pH", 5.0, 8.5, 6.8, 0.1)
    with col2:
        st.markdown("**Management & Crop**")
        fertilizer = st.slider("Fertilizer (kg)", 20, 400, 120, 5)
        area = st.slider("Area Planted (Acres)", 10.0, 250.0, 100.0, 5.0)
        crop = st.selectbox("Crop Type", sorted(df["crop_name"].unique()))
        soil = st.selectbox("Soil Type", sorted(df["soil_type"].unique()))
    
    input_dict = {
        "rainfall_mm": rainfall, "average_temperature_c": temperature,
        "soil_ph": soil_ph, "area_planted_acres": area, "fertilizer_used_kg": fertilizer
    }
    for col in feature_cols:
        if col.startswith("crop_name_"):
            input_dict[col] = 1 if col == f"crop_name_{crop}" else 0
        elif col.startswith("soil_type_"):
            input_dict[col] = 1 if col == f"soil_type_{soil}" else 0
    
    input_df = pd.DataFrame([input_dict])[feature_cols]
    prediction = max(0, model.predict(input_df)[0])
    
    st.markdown(f"""
    <div class="pred-box">
        🌾 Predicted Yield = <strong>{prediction:.2f} tons</strong>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### Scenario Comparison")
    
    col_a, col_b = st.columns([1, 3])
    with col_a:
        if st.button("💾 Save Current Scenario", use_container_width=True):
            scenario = {
                "Crop": crop, "Soil": soil, "Rainfall": rainfall,
                "Temp": temperature, "pH": soil_ph, "Fertilizer": fertilizer,
                "Area": area, "Predicted Yield": round(prediction, 2)
            }
            st.session_state.saved_scenarios.append(scenario)
            st.success("Scenario saved!")
    
    with col_b:
        if st.button("🗑️ Clear All Scenarios", use_container_width=True):
            st.session_state.saved_scenarios = []
            st.rerun()
    
    if st.session_state.saved_scenarios:
        scenario_df = pd.DataFrame(st.session_state.saved_scenarios)
        st.dataframe(scenario_df, use_container_width=True, hide_index=True)
        
        csv = scenario_df.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Download Scenarios as CSV", data=csv,
                           file_name="yield_scenarios.csv", mime="text/csv")
    else:
        st.caption("Save different input combinations to compare predicted yields side-by-side.")

# =========================================================
# 5. CROP PERFORMANCE
# =========================================================
elif page == "Crop Performance":
    st.markdown("# Crop Performance Summary")
    st.caption("Average environmental conditions and yield performance for each crop type.")
    
    summary = (df.groupby("crop_name")
                 .agg({
                     "rainfall_mm": "mean",
                     "average_temperature_c": "mean",
                     "soil_ph": "mean",
                     "yield_tons": "mean"
                 })
                 .round(2)
                 .reset_index())
    
    summary.columns = ["Crop", "Rainfall (mm)", "Temperature (°C)", "Soil pH", "Avg Yield (tons)"]
    summary = summary.sort_values("Avg Yield (tons)", ascending=False)
    
    selected_crops = st.multiselect(
        "Filter Crops to Compare",
        options=summary["Crop"].tolist(),
        default=summary["Crop"].tolist()
    )
    
    filtered = summary[summary["Crop"].isin(selected_crops)] if selected_crops else summary
    
    st.dataframe(
        filtered.style
            .background_gradient(subset=["Avg Yield (tons)"], cmap="Greens")
            .format({
                "Rainfall (mm)": "{:.1f}",
                "Temperature (°C)": "{:.1f}",
                "Soil pH": "{:.2f}",
                "Avg Yield (tons)": "{:.2f}"
            }),
        use_container_width=True,
        height=400,
        hide_index=True
    )
    
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("📥 Download Table as CSV", data=csv,
                       file_name="crop_performance_summary.csv", mime="text/csv")
    
    if not filtered.empty:
        best = filtered.iloc[0]
        worst = filtered.iloc[-1]
        st.success(f"**Top Performer:** {best['Crop']} — **{best['Avg Yield (tons)']:.1f} tons** "
                   f"(Rainfall ≈ {best['Rainfall (mm)']:.0f} mm, Temp ≈ {best['Temperature (°C)']:.1f}°C)")
        st.info(f"**Lowest Performer:** {worst['Crop']} — **{worst['Avg Yield (tons)']:.1f} tons**. "
                f"Optimizing fertilizer and soil conditions may improve results.")