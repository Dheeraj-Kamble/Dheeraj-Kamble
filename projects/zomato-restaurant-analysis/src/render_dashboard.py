"""Render a shareable dashboard preview from the cleaned Kaggle dataset."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/processed/restaurants_clean.csv")
out = ROOT / "dashboard_preview.png"

NAVY = "#14283F"
INK = "#26374A"
MUTED = "#718096"
ORANGE = "#F28C45"
TEAL = "#178F8A"
PALE = "#F3F6F8"
WHITE = "#FFFFFF"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig = plt.figure(figsize=(16, 9), facecolor=PALE)
fig.text(.045, .94, "ZOMATO  /  BENGALURU", color=TEAL, fontsize=10, weight="bold")
fig.text(.045, .895, "Restaurant landscape", color=NAVY, fontsize=26, weight="bold")
fig.text(.045, .858, "A snapshot of listings, customer ratings, cuisine mix and service options", color=MUTED, fontsize=11)

ratings = df.rating.dropna()
online = df[df.online_order.isin(["Yes", "No"])].groupby("online_order").rating.mean()
total = len(df)
rated_n = len(ratings)
median_cost = df.approx_cost_for_two.median()
online_share = (df.online_order == "Yes").mean()

# KPI strip
kpis = [("RESTAURANT LISTINGS", f"{total:,}"), ("WITH A RATING", f"{rated_n:,}  ·  {rated_n/total:.1%}"), ("MEDIAN RATING", f"{ratings.median():.1f} / 5"), ("MEDIAN COST FOR TWO", f"₹{median_cost:,.0f}"), ("ONLINE ORDER AVAILABLE", f"{online_share:.0%}")]
for i, (label, value) in enumerate(kpis):
    x = .045 + i * .185
    fig.text(x, .79, label, fontsize=8, color=MUTED, weight="bold")
    fig.text(x, .744, value, fontsize=18, color=NAVY, weight="bold")
    if i < 4:
        fig.add_artist(plt.Line2D([x+.168, x+.168], [.73, .805], transform=fig.transFigure, color="#D7E0E7", linewidth=1))

ax1 = fig.add_axes([.055, .43, .41, .20], facecolor=WHITE)
ax2 = fig.add_axes([.535, .43, .41, .20], facecolor=WHITE)
ax3 = fig.add_axes([.055, .11, .41, .19], facecolor=WHITE)
ax4 = fig.add_axes([.535, .11, .41, .19], facecolor=WHITE)
for ax in (ax1, ax2, ax3, ax4):
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    ax.grid(axis="x", color="#E9EEF2", linewidth=.8)
    ax.set_axisbelow(True)

location = df.groupby("location").size().sort_values(ascending=False).head(6).sort_values()
ax1.barh(location.index.astype(str), location.values, color=TEAL, height=.68)
ax1.set_title("WHERE THE LISTINGS ARE", loc="left", color=NAVY, fontsize=11, weight="bold", pad=14)
ax1.set_xlabel("Restaurant listings", color=MUTED, labelpad=8)
ax1.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x/1000:.0f}k"))
ax1.set_xlim(0, location.max()*1.2)
for j, v in enumerate(location.values): ax1.text(v + location.max()*.02, j, f"{v:,}", va="center", color=INK, fontsize=8)

cuisine = df[["cuisines"]].dropna().copy()
cuisine["cuisine"] = cuisine.cuisines.str.split(r"\s*,\s*")
cuisine = cuisine.explode("cuisine").cuisine.value_counts().head(6).sort_values()
ax2.barh(cuisine.index.astype(str), cuisine.values, color=ORANGE, height=.68)
ax2.set_title("CUISINES WITH THE MOST LISTINGS", loc="left", color=NAVY, fontsize=11, weight="bold", pad=12)
ax2.set_xlabel("Listings mentioning cuisine", color=MUTED, labelpad=7)
ax2.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x/1000:.0f}k"))
ax2.set_xlim(0, cuisine.max()*1.2)
for j, v in enumerate(cuisine.values): ax2.text(v + cuisine.max()*.02, j, f"{v/1000:.1f}k", va="center", color=INK, fontsize=8)

ax3.hist(ratings, bins=[0,1,2,3,4,5.01], color=NAVY, edgecolor=WHITE, rwidth=.78)
ax3.set_title("RATING DISTRIBUTION", loc="left", color=NAVY, fontsize=11, weight="bold", pad=10)
ax3.set_xlabel("Rating out of 5", color=MUTED, labelpad=6)
ax3.set_ylabel("Listings", color=MUTED)
ax3.set_xticks([.5, 1.5, 2.5, 3.5, 4.5], ["0–1", "1–2", "2–3", "3–4", "4–5"])
ax3.grid(axis="y", color="#E9EEF2", linewidth=.8); ax3.grid(axis="x", visible=False)

ax4.set_title("RATINGS BY ONLINE ORDER", loc="left", color=NAVY, fontsize=10, weight="bold", pad=8)
order = [x for x in ["No", "Yes"] if x in online.index]
means = online.reindex(order)
ax4.bar(order, means.values, color=[TEAL, ORANGE][:len(order)], width=.48)
ax4.set_ylim(0, 5)
ax4.set_ylabel("Average rating out of 5", color=MUTED)
ax4.grid(axis="y", color="#E9EEF2", linewidth=.8); ax4.grid(axis="x", visible=False)
for i, flag in enumerate(order):
    n = int(df.loc[df.online_order == flag, "rating"].notna().sum())
    ax4.text(i, means.iloc[i] + .12, f"{means.iloc[i]:.2f}  ·  {n:,} rated listings", ha="center", color=INK, fontsize=9)
fig.text(.045, .055, "Source: Kaggle · rishikeshkonapure/zomato  |  Historical listing snapshot; descriptive comparisons only", color=MUTED, fontsize=8)
fig.savefig(out, dpi=180, facecolor=PALE, bbox_inches="tight")
print(out)
