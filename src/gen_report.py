import argparse
import sqlite3
from datetime import datetime
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import seaborn as sns

warnings.filterwarnings("ignore")

# -------------------------------------------------
# Visual Theme
# -------------------------------------------------
BG     = "#0B1120"
CARD   = "#1E293B"
ACCENT = "#22D3EE"
GREEN  = "#4ADE80"
TEXT   = "#F1F5F9"
MUTED  = "#94A3B8"
GRID   = "#334155"
ORANGE = "#F59E0B"
RED    = "#F43F5E"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": TEXT,
    "figure.facecolor": BG,
    "axes.facecolor": CARD,
    "grid.color": GRID,
    "grid.alpha": 0.25,
})

# -------------------------------------------------
# Data Loading
# -------------------------------------------------
def load_data():
    conn = sqlite3.connect("smart_agri.db")
    farms   = pd.read_sql("SELECT * FROM Farms", conn)
    crops   = pd.read_sql("SELECT * FROM Crops", conn)
    harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)
    conn.close()

    df = (harvest
          .merge(farms, on="farm_id")
          .merge(crops, on="crop_id"))
    df["yield_per_acre"] = df["yield_tons"] / df["area_planted_acres"]
    return df

# -------------------------------------------------
# Insights Engine
# -------------------------------------------------
def compute_insights(data: pd.DataFrame, is_farm: bool):
    avg_yield = data["yield_tons"].mean()
    avg_ypa   = data["yield_per_acre"].mean()
    avg_rain  = data["rainfall_mm"].mean()
    avg_temp  = data["average_temperature_c"].mean()
    avg_ph    = data["soil_ph"].mean()
    avg_fert  = data["fertilizer_used_kg"].mean()

    season_yield = data.groupby("season")["yield_tons"].mean()
    best_season  = season_yield.idxmax()
    best_season_val = season_yield.max()

    recs = []

    if avg_rain < 600:
        recs.append(
            f"Average rainfall is only {avg_rain:.0f} mm. Historical data shows a sharp yield drop "
            f"below the 600 mm threshold. Recommend installing or expanding supplemental irrigation "
            f"before the next growing season."
        )
    elif avg_rain > 1050:
        recs.append(
            f"High average rainfall ({avg_rain:.0f} mm) is observed. Prioritize drainage infrastructure "
            f"to mitigate water-logging risk, particularly during Kharif."
        )
    else:
        recs.append(
            f"Rainfall ({avg_rain:.0f} mm) lies in a favourable operational window for the majority of crops."
        )

    if avg_ph < 6.0:
        recs.append(
            f"Soil pH averages {avg_ph:.2f} (mildly acidic). Application of agricultural lime is advised "
            f"to move pH toward the optimal 6.5–7.0 band and improve nutrient availability."
        )
    elif avg_ph > 7.5:
        recs.append(
            f"Soil pH averages {avg_ph:.2f} (alkaline). Incorporation of organic matter or sulphur-based "
            f"amendments will help restore nutrient uptake efficiency."
        )
    else:
        recs.append(
            f"Soil pH ({avg_ph:.2f}) is within the agronomically preferred range."
        )

    recs.append(
        f"Historically the strongest season is {best_season} "
        f"(mean yield {best_season_val:.1f} t). Allocate labour, fertilizer and irrigation priority to this window."
    )

    if is_farm:
        crop_perf = data.groupby("crop_name")["yield_tons"].mean().sort_values(ascending=False)
        top_crop  = crop_perf.index[0]
        top_val   = crop_perf.iloc[0]
        recs.append(
            f"On this farm the highest average yield is delivered by {top_crop} ({top_val:.1f} t). "
            f"Consider a modest expansion of area under {top_crop} if market prices remain supportive."
        )

    return {
        "avg_yield": avg_yield,
        "avg_ypa": avg_ypa,
        "avg_rain": avg_rain,
        "avg_temp": avg_temp,
        "avg_ph": avg_ph,
        "avg_fert": avg_fert,
        "best_season": best_season,
        "best_season_val": best_season_val,
        "recs": recs,
        "n_records": len(data),
    }

# -------------------------------------------------
# Helpers
# -------------------------------------------------
def add_header(fig, title, subtitle, generated_on):
    fig.text(0.5, 0.955, "SMART AGRICULTURE ANALYTICS PLATFORM",
             ha="center", va="top", fontsize=11, color=ACCENT,
             fontweight="bold")
    fig.text(0.5, 0.915, title,
             ha="center", va="top", fontsize=18, color=TEXT, fontweight="bold")
    fig.text(0.5, 0.875, subtitle,
             ha="center", va="top", fontsize=11, color=MUTED)
    fig.text(0.5, 0.845, f"Generated  {generated_on}",
             ha="center", va="top", fontsize=8, color="#64748B")

def add_footer(fig, page_num, total_pages=3):
    fig.text(0.5, 0.025,
             f"MIT-WPU  •  Smart Agriculture Project  •  Page {page_num} of {total_pages}",
             ha="center", va="bottom", fontsize=7.5, color="#64748B")

def draw_card(ax, x, y, w, h):
    card = FancyBboxPatch((x, y), w, h,
                          boxstyle="round,pad=0.012,rounding_size=0.015",
                          facecolor=CARD, edgecolor=GRID,
                          linewidth=1.0, transform=ax.transAxes,
                          clip_on=False)
    ax.add_patch(card)

# -------------------------------------------------
# PAGE 1 – Executive Summary
# -------------------------------------------------
def page_summary(pdf, data, target_name, is_farm, insights, generated_on):
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    title = "Farm Planning Report" if is_farm else "Crop Planning Report"
    subtitle = f"{'Farm' if is_farm else 'Crop'}  •  {target_name}"
    add_header(fig, title, subtitle, generated_on)

    # KPI cards
    kpis = [
        ("Avg Yield", f"{insights['avg_yield']:.1f} t", 13),
        ("Yield / Acre", f"{insights['avg_ypa']:.2f} t", 13),
        ("Best Season", insights['best_season'], 11),
        ("Records", f"{insights['n_records']}", 13),
    ]
    card_w = 0.205
    card_h = 0.10
    start_x = 0.07
    gap = 0.02

    for i, (label, value, fsize) in enumerate(kpis):
        x = start_x + i * (card_w + gap)
        draw_card(ax, x, 0.70, card_w, card_h)
        fig.text(x + card_w/2, 0.770, value,
                 ha="center", va="center", fontsize=fsize, color=ACCENT, fontweight="bold")
        fig.text(x + card_w/2, 0.725, label,
                 ha="center", va="center", fontsize=8, color=MUTED)

    # Left: Climate & Soil
    fig.text(0.08, 0.65, "CLIMATE & SOIL PROFILE", fontsize=10,
             color=GREEN, fontweight="bold")

    climate_lines = [
        f"Average Rainfall          {insights['avg_rain']:.1f} mm",
        f"Average Temperature       {insights['avg_temp']:.1f} °C",
        f"Average Soil pH           {insights['avg_ph']:.2f}",
        f"Average Fertilizer        {insights['avg_fert']:.0f} kg",
    ]
    for i, line in enumerate(climate_lines):
        fig.text(0.08, 0.610 - i*0.032, line,
                 fontsize=9.5, color=TEXT, family="monospace")

    # Right: Recommendations
    fig.text(0.52, 0.65, "PLANNING RECOMMENDATIONS", fontsize=10,
             color=GREEN, fontweight="bold")

    y = 0.61
    max_chars = 62

    for idx, rec in enumerate(insights["recs"], 1):
        words = rec.split()
        lines, cur = [], ""
        for w in words:
            if len(cur + " " + w) <= max_chars:
                cur = (cur + " " + w).strip()
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)

        fig.text(0.52, y, f"{idx}.", fontsize=9, color=ACCENT, fontweight="bold")
        for j, line in enumerate(lines):
            fig.text(0.55, y - j*0.025, line, fontsize=8.3, color=TEXT)

        y -= 0.025 * len(lines) + 0.018

        if y < 0.12:
            break

    add_footer(fig, 1)
    pdf.savefig(fig, facecolor=BG)
    plt.close()

# -------------------------------------------------
# PAGE 2 – Yield Trend
# -------------------------------------------------
def page_trend(pdf, data, target_name, insights, generated_on):
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(CARD)

    trend = data.groupby("year")["yield_tons"].mean()
    years = trend.index.astype(int)

    ax.plot(years, trend.values, color=GREEN, linewidth=2.6,
            marker="o", markersize=8, markerfacecolor=ACCENT,
            markeredgecolor=BG, markeredgewidth=1.5)
    ax.fill_between(years, trend.values, alpha=0.15, color=GREEN)

    ax.axhline(insights["avg_yield"], color=ORANGE, linestyle="--",
               linewidth=1.4, label=f"Overall Average  ({insights['avg_yield']:.1f} t)")

    ax.set_title(f"Yield Trend Over Years  —  {target_name}",
                 color=TEXT, fontsize=14, fontweight="bold", pad=16)
    ax.set_xlabel("Year", fontsize=10)
    ax.set_ylabel("Average Yield (tons)", fontsize=10)
    ax.set_xticks(years)
    ax.legend(facecolor=CARD, edgecolor=GRID, labelcolor=TEXT, fontsize=9)
    ax.grid(True, alpha=0.25)

    for spine in ax.spines.values():
        spine.set_color(GRID)

    add_footer(fig, 2)

    plt.tight_layout(rect=[0.04, 0.05, 0.96, 0.93])
    pdf.savefig(fig, facecolor=BG)
    plt.close()

# -------------------------------------------------
# PAGE 3 – Deep Insights
# -------------------------------------------------
def page_insights(pdf, data, target_name, insights, generated_on):
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.patch.set_facecolor(BG)
    gs = gridspec.GridSpec(2, 2, figure=fig,
                           left=0.08, right=0.95, top=0.88, bottom=0.10,
                           wspace=0.28, hspace=0.35)

    # 1. Season comparison
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(CARD)
    season_data = data.groupby("season")["yield_tons"].mean().sort_values()
    colors = [GREEN if s == insights["best_season"] else "#3B82F6"
              for s in season_data.index]
    ax1.barh(season_data.index, season_data.values, color=colors, height=0.55)
    ax1.set_title("Average Yield by Season", color=TEXT, fontsize=11, fontweight="bold")
    ax1.set_xlabel("Avg Yield (tons)", fontsize=9)
    for spine in ax1.spines.values():
        spine.set_color(GRID)
    ax1.tick_params(colors=MUTED)

    # 2. Rainfall vs Yield
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(CARD)
    ax2.scatter(data["rainfall_mm"], data["yield_tons"],
                alpha=0.6, c="#38BDF8", s=25, edgecolors="none")
    ax2.axvline(600, color=RED, linestyle="--", linewidth=1.3, label="600 mm threshold")
    ax2.set_title("Rainfall vs Yield", color=TEXT, fontsize=11, fontweight="bold")
    ax2.set_xlabel("Rainfall (mm)", fontsize=9)
    ax2.set_ylabel("Yield (tons)", fontsize=9)
    ax2.legend(facecolor=CARD, edgecolor=GRID, labelcolor=TEXT, fontsize=8)
    for spine in ax2.spines.values():
        spine.set_color(GRID)
    ax2.tick_params(colors=MUTED)

    # 3. Temperature distribution
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor(CARD)
    sns.kdeplot(data=data, x="average_temperature_c", fill=True,
                color=ACCENT, alpha=0.25, ax=ax3, linewidth=2.0)
    ax3.axvline(insights["avg_temp"], color=ORANGE, linestyle="--",
                linewidth=1.3, label=f"Mean {insights['avg_temp']:.1f} °C")
    ax3.set_title("Temperature Distribution", color=TEXT, fontsize=11, fontweight="bold")
    ax3.set_xlabel("Temperature (°C)", fontsize=9)
    ax3.set_ylabel("Density", fontsize=9)
    ax3.legend(facecolor=CARD, edgecolor=GRID, labelcolor=TEXT, fontsize=8)
    for spine in ax3.spines.values():
        spine.set_color(GRID)
    ax3.tick_params(colors=MUTED)

    # 4. Top crops or Soil pH
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor(CARD)

    if "crop_name" in data.columns and data["crop_name"].nunique() > 1:
        top = (data.groupby("crop_name")["yield_tons"]
               .mean().sort_values(ascending=False).head(6))
        ax4.barh(top.index[::-1], top.values[::-1], color="#3B82F6", height=0.55)
        ax4.set_title("Top Crops by Avg Yield", color=TEXT, fontsize=11, fontweight="bold")
        ax4.set_xlabel("Avg Yield (tons)", fontsize=9)
    else:
        ax4.scatter(data["soil_ph"], data["yield_tons"],
                    alpha=0.6, c=GREEN, s=25, edgecolors="none")
        ax4.set_title("Soil pH vs Yield", color=TEXT, fontsize=11, fontweight="bold")
        ax4.set_xlabel("Soil pH", fontsize=9)
        ax4.set_ylabel("Yield (tons)", fontsize=9)

    for spine in ax4.spines.values():
        spine.set_color(GRID)
    ax4.tick_params(colors=MUTED)

    fig.suptitle(f"Additional Analytical Insights  —  {target_name}",
                 color=GREEN, fontsize=13, fontweight="bold", y=0.95)

    add_footer(fig, 3)

    pdf.savefig(fig, facecolor=BG)
    plt.close()

# -------------------------------------------------
# Main Report Builder
# -------------------------------------------------
def create_report(data, target_name, is_farm, output_file):
    insights = compute_insights(data, is_farm)
    generated_on = datetime.now().strftime("%d %B %Y, %H:%M")

    with PdfPages(output_file) as pdf:
        page_summary(pdf, data, target_name, is_farm, insights, generated_on)
        page_trend(pdf, data, target_name, insights, generated_on)
        page_insights(pdf, data, target_name, insights, generated_on)

    print(f"✅ Report generated → {output_file}")

# -------------------------------------------------
# CLI
# -------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Advanced Farm / Crop Planning Report")
    parser.add_argument("--farm_id", type=int, help="Farm ID")
    parser.add_argument("--crop", type=str, help="Crop name")
    parser.add_argument("--output", type=str, default=None, help="Output PDF path")
    args = parser.parse_args()

    if not args.farm_id and not args.crop:
        print("Provide either --farm_id or --crop")
        print("Examples:")
        print("  python generate_report.py --farm_id 1")
        print("  python generate_report.py --crop Cotton")
        print("  python generate_report.py --farm_id 5 --output my_farm_report.pdf")
        return

    df = load_data()

    if args.farm_id:
        data = df[df["farm_id"] == args.farm_id]
        if data.empty:
            print(f"❌ No records for farm_id={args.farm_id}")
            return
        target = data["farm_name"].iloc[0]
        is_farm = True
        default_name = f"farm_{args.farm_id}_report.pdf"
        print(f"Generating advanced report for Farm: {target} (ID {args.farm_id})")
    else:
        data = df[df["crop_name"].str.lower() == args.crop.lower()]
        if data.empty:
            print(f"❌ No records for crop '{args.crop}'")
            print("Available:", ", ".join(sorted(df["crop_name"].unique())))
            return
        target = data["crop_name"].iloc[0]
        is_farm = False
        default_name = f"crop_{target.lower()}_report.pdf"
        print(f"Generating advanced report for Crop: {target}")

    output = args.output or default_name
    create_report(data, target, is_farm, output)

if __name__ == "__main__":
    main()