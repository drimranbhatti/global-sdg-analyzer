# SDG Poverty Analyzer

Country-level analysis of poverty drivers (UN SDG 1, No Poverty) using only free public data.
First country: **Pakistan (PAK)**. Works for any country code, e.g. `BGD`, `IND`, `NGA`.

## Run it

```bash
pip install requests pandas scipy
python fetch.py PAK      # downloads World Bank indicators 1960-2025 -> data/PAK_wdi_1960_2025.csv
python analyze.py PAK    # decade table, IMF-drawing-year tests, correlations -> data/PAK_enriched.csv
```

## Data sources (free, no API key)
- World Bank Indicators API v2: https://api.worldbank.org/v2/ (poverty, growth, inflation, debt, IMF credit, mortality, life expectancy)
- World Bank Poverty and Inequality Platform (PIP): https://pip.worldbank.org/api (survey-based poverty estimates; planned)
- UN SDG Global Database / SDG API: https://unstats.un.org/SDGAPI/ (planned; labelled a test API by UNSD, cross-check against WDI)
- UNDP / OPHI Global Multidimensional Poverty Index (planned)

## What the Pakistan run shows (1960-2025)
Results: `results/PAK_analysis.txt`.
- Years when IMF credit outstanding rose ("drawing years", 36 of 55) vs other years show **no statistically significant** difference in income growth, inflation, consumption growth or child-mortality decline (Mann-Whitney p > 0.2 for each); next-year effects are also not significant (p > 0.35).
- National poverty fell from 64.3% (2001) to 22.2% (2018) while IMF credit stood at roughly 2-3% of GDP, then rose to 28.9% (2024).
- Poverty rises in periods of weak growth, high inflation and heavy debt service (1990s; 2020s).

## Limits
- Poverty data is sparse: 10 national-line points (2001-2024) and 14 international-line points (1987-2024). Long-run welfare is proxied by child mortality, life expectancy and income growth.
- "IMF drawing year" is a proxy (IMF credit outstanding increased), not an official program date list.
- Correlation is not causation: countries borrow when a crisis has already begun. Level correlations with child mortality mostly reflect two long trends moving together.
- Small samples; treat results as exploratory.

Public data only. Not investment, legal or policy advice.
