import requests, pandas as pd, sys
C=(sys.argv[1] if len(sys.argv)>1 else "PAK").upper()
IND={
"SI.POV.NAHC":"poverty_national_pct",
"SI.POV.DDAY":"poverty_intl_line_pct",
"SI.POV.GINI":"gini",
"NY.GDP.PCAP.KD.ZG":"gdp_pc_growth",
"FP.CPI.TOTL.ZG":"inflation",
"SL.UEM.TOTL.ZS":"unemployment",
"DT.DOD.DECT.CD":"ext_debt_usd",
"DT.DOD.DIMF.CD":"imf_credit_usd",
"DT.TDS.DECT.CD":"ext_debt_service_usd",
"NY.GDP.MKTP.CD":"gdp_usd",
"SH.DYN.MORT":"child_mortality_per1000",
"SP.DYN.LE00.IN":"life_expectancy",
"NE.CON.PRVT.PC.KD.ZG":"priv_cons_pc_growth",
"PA.NUS.FCRF":"lcu_per_usd",
"USA:FP.CPI.TOTL":"us_cpi",
}
frames={}
for code,name in IND.items():
    ctry=C
    if ':' in code: ctry,code=code.split(':')
    for attempt in range(4):
        try:
            r = requests.get(
                f"https://api.worldbank.org/v2/country/{ctry}/indicator/{code}",
                params={"format": "json", "per_page": 100, "date": "1960:2025"},
                timeout=90,
            )
            r.raise_for_status()
            j = r.json()
            if not isinstance(j, list) or len(j) != 2 or not isinstance(j[1], list):
                raise ValueError(f"Invalid World Bank response for {ctry} {code}")
            rows = j[1]
            break
        except (requests.RequestException, ValueError) as error:
            if attempt == 3:
                raise
            print("retry", code, type(error).__name__)
    s=pd.Series({int(x["date"]):x["value"] for x in rows if x["value"] is not None},name=name)
    frames[name]=s
    print(name,len(s),(s.index.min(),s.index.max()) if len(s) else None)
df=pd.DataFrame(frames).sort_index(); df.index.name="year"
df.to_csv(f"data/{C}_wdi_1960_2025.csv"); print(df.shape)
