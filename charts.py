"""Make charts from data/{C}_enriched.csv -> charts/{C}_*.png  (usage: python charts.py PAK)"""
import sys, os
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

C = (sys.argv[1] if len(sys.argv) > 1 else "PAK").upper()
df = pd.read_csv(f"data/{C}_enriched.csv")
os.makedirs("charts", exist_ok=True)
BLUE, ORANGE, GREY = "#1f5fa8", "#d9822b", "#8a8f98"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "figure.dpi": 130})
SRC = "Source: World Bank WDI. Correlation is not cause."

def save(fig, name):
    fig.text(0.01, 0.01, SRC, fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, .03, 1, 1))
    fig.savefig(f"charts/{C}_{name}.png"); plt.close(fig)

# 1 poverty (sparse survey years, so markers + line)
fig, ax = plt.subplots(figsize=(8, 4.5))
for col, lab, colr in [("poverty_national_pct", "National poverty line", BLUE),
                       ("poverty_intl_line_pct", "International line ($3.00/day)", ORANGE)]:
    s = df.dropna(subset=[col])
    if len(s): ax.plot(s.year, s[col], "-o", color=colr, label=lab, lw=2, ms=5)
ax.set_title(f"{C}: share of people in poverty (survey years only)"); ax.set_ylabel("% of population")
ax.legend(frameon=False); save(fig, "poverty")

# 2 growth & inflation by decade
d = df.assign(decade=(df.year // 10) * 10).groupby("decade")[["gdp_pc_growth", "inflation"]].mean()
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
d.gdp_pc_growth.plot.bar(ax=axes[0], color=BLUE, width=.6); axes[0].set_title("Income growth per person (avg %/yr)")
d.inflation.plot.bar(ax=axes[1], color=ORANGE, width=.6); axes[1].set_title("Inflation (avg %/yr)")
for a in axes: a.set_xlabel(""); a.set_xticklabels([f"{int(x)}s" for x in d.index], rotation=0)
save(fig, "decades")

# 3 debt service and IMF credit, % of GDP
fig, ax = plt.subplots(figsize=(8, 4.5))
for col, lab, colr in [("debt_serv_gdp", "External debt service", BLUE), ("imf_gdp", "IMF credit outstanding", ORANGE)]:
    s = df.dropna(subset=[col]); ax.plot(s.year, s[col], color=colr, lw=2, label=lab)
ax.set_title(f"{C}: debt service and IMF credit (% of GDP)"); ax.set_ylabel("% of GDP"); ax.legend(frameon=False)
save(fig, "debt")

# 4 IMF-drawing years vs other years (proxy: year IMF credit outstanding rose)
g = df.dropna(subset=["imf_draw"]).groupby("imf_draw")[["gdp_pc_growth", "inflation", "priv_cons_pc_growth"]].mean()
if len(g) == 2:
    g.index = ["Other years" if not i else "IMF-drawing years" for i in g.index]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    g.T.rename(index={"gdp_pc_growth": "Income growth", "inflation": "Inflation", "priv_cons_pc_growth": "Consumption growth"}
              ).plot.bar(ax=ax, color=[GREY, BLUE], width=.6, rot=0)
    ax.set_title(f"{C}: IMF-drawing years vs other years (avg %)\nProxy, not official programme dates; mostly not statistically significant")
    ax.legend(frameon=False); save(fig, "imf_years")
print("charts for", C)

# 5 dollar values over time (nominal vs inflation-adjusted to latest US-dollar year)
if "real_ext_debt_usd" in df and df.real_ext_debt_usd.notna().any():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    for col, lab, colr in [("ext_debt_usd", "External debt", BLUE), ("imf_credit_usd", "IMF credit", ORANGE)]:
        s = df.dropna(subset=[col]); axes[0].plot(s.year, s[col] / 1e9, color=colr, lw=2, label=lab + " (nominal)")
        r = df.dropna(subset=["real_" + col]); axes[0].plot(r.year, r["real_" + col] / 1e9, color=colr, lw=1.5, ls="--", label=lab + " (real)")
    axes[0].set_title("Dollar value, US$ billions"); axes[0].legend(frameon=False, fontsize=8)
    s = df.dropna(subset=["ext_debt_service_usd"]); axes[1].plot(s.year, s.ext_debt_service_usd / 1e9, color=BLUE, lw=2, label="Debt service (nominal)")
    r = df.dropna(subset=["real_ext_debt_service_usd"]); axes[1].plot(r.year, r.real_ext_debt_service_usd / 1e9, color=BLUE, lw=1.5, ls="--", label="Debt service (real)")
    axes[1].set_title("Yearly debt payments, US$ billions"); axes[1].legend(frameon=False, fontsize=8)
    fig.suptitle(f"{C}: dollar values over time (real = adjusted by US CPI to the latest US CPI year)", fontsize=10)
    save(fig, "dollars")

# 6 exchange rate
if "lcu_per_usd" in df and df.lcu_per_usd.notna().any():
    fig, ax = plt.subplots(figsize=(8, 4.5)); s = df.dropna(subset=["lcu_per_usd"])
    ax.plot(s.year, s.lcu_per_usd, color=BLUE, lw=2); ax.set_yscale("log")
    ax.set_title(f"{C}: local currency per US dollar (log scale)"); ax.set_ylabel("per US$1")
    save(fig, "exchange_rate")
