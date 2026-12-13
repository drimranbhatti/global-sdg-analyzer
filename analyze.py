import sys
C=(sys.argv[1] if len(sys.argv)>1 else "PAK").upper()
import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv(f"data/{C}_wdi_1960_2025.csv",index_col="year")
d["ext_debt_gdp"]=d.ext_debt_usd/d.gdp_usd*100
d["imf_gdp"]=d.imf_credit_usd/d.gdp_usd*100
d["debt_serv_gdp"]=d.ext_debt_service_usd/d.gdp_usd*100
base=d.us_cpi.dropna().iloc[-1] if d.us_cpi.notna().any() else None
for c in ["ext_debt_usd","imf_credit_usd","ext_debt_service_usd","gdp_usd"]:
    d["real_"+c]=d[c]*(base/d.us_cpi) if base else float("nan")
d["imf_change"]=d.imf_credit_usd.diff()
d["imf_draw"]=d.imf_change>0            # IMF credit rising = net drawing year
d["mort_chg_pct"]=d.child_mortality_per1000.pct_change()*100
d["life_gain"]=d.life_expectancy.diff()
d.to_csv(f"data/{C}_enriched.csv")
pd.set_option("display.width",200); pd.set_option("display.float_format","{:.2f}".format)

print("=== A. BY DECADE ===")
d["decade"]=(d.index//10*10).astype(str)+"s"
g=d.groupby("decade").agg(gdp_pc_growth=("gdp_pc_growth","mean"),inflation=("inflation","mean"),
 child_mort_end=("child_mortality_per1000","last"),life_exp_end=("life_expectancy","last"),
 ext_debt_gdp=("ext_debt_gdp","mean"),debt_serv_gdp=("debt_serv_gdp","mean"),imf_gdp=("imf_gdp","mean"))
print(g)

print("\n=== B. IMF NET-DRAWING YEARS vs OTHER YEARS (1971-2025) ===")
x=d.loc[1971:2025]
cols=["gdp_pc_growth","inflation","priv_cons_pc_growth","mort_chg_pct","life_gain"]
rows=[]
for c in cols:
    a=x.loc[x.imf_draw,c].dropna(); b=x.loc[~x.imf_draw,c].dropna()
    p=stats.mannwhitneyu(a,b).pvalue if len(a)>3 and len(b)>3 else np.nan
    rows.append((c,len(a),a.mean(),len(b),b.mean(),p))
print(pd.DataFrame(rows,columns=["metric","n_draw","mean_draw","n_other","mean_other","MWU_p"]))
print("draw years:",int(x.imf_draw.sum()),"of",len(x))

print("\n=== C. NEXT-YEAR EFFECT: IMF drawing in year t -> outcomes in t+1 ===")
y=d.copy()
for c in ["gdp_pc_growth","inflation","priv_cons_pc_growth"]:
    y[c+"_next"]=y[c].shift(-1)
x=y.loc[1971:2024]
for c in ["gdp_pc_growth_next","inflation_next","priv_cons_pc_growth_next"]:
    a=x.loc[x.imf_draw,c].dropna(); b=x.loc[~x.imf_draw,c].dropna()
    p=stats.mannwhitneyu(a,b).pvalue if len(a)>3 and len(b)>3 else float("nan")
    print(f"{c:28s} after-draw {a.mean():6.2f} (n={len(a)})  after-other {b.mean():6.2f} (n={len(b)})  p={p:.3f}" + ("" if p==p else "  (sample too small)"))

print("\n=== D. POVERTY OBSERVATIONS (sparse) with IMF credit/GDP, inflation ===")
print(d.loc[d.poverty_national_pct.notna()|d.poverty_intl_line_pct.notna(),
  ["poverty_national_pct","poverty_intl_line_pct","gini","imf_gdp","inflation","gdp_pc_growth","debt_serv_gdp"]])

print("\n=== E. CORRELATIONS (Spearman, 1971-2024) ===")
z=d.loc[1971:2024,["child_mortality_per1000","life_expectancy","gdp_pc_growth","inflation","imf_gdp","ext_debt_gdp","debt_serv_gdp"]]
print(z.corr(method="spearman").loc[["imf_gdp","ext_debt_gdp","debt_serv_gdp","inflation"],["gdp_pc_growth","inflation","child_mortality_per1000"]])
print("\nDiffs (changes), IMF credit/GDP change vs gdp growth same year / next year:")
dd=d.loc[1971:2024]
r1=stats.spearmanr(dd.imf_gdp.diff().dropna(),dd.gdp_pc_growth.loc[dd.imf_gdp.diff().dropna().index]);
nxt=dd.gdp_pc_growth.shift(-1).loc[dd.imf_gdp.diff().dropna().index].dropna()
r2=stats.spearmanr(dd.imf_gdp.diff().loc[nxt.index],nxt)
print("same-year rho=%.2f p=%.3f | next-year rho=%.2f p=%.3f"%(r1[0],r1[1],r2[0],r2[1]))
