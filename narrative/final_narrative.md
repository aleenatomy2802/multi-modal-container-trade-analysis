# Maritime and Rail Integration: Container Flow Shifts Across 49 Economies (2019–2022)
## Final Written Narrative — CS 4379G Supply Chain and Shipping Route Analysis

---

## 1. Research Question and Motivation

Global container shipping is the backbone of international trade — roughly 80% of world trade by volume moves by sea. The 2019–2022 period is analytically significant because it spans three distinct phases: pre-pandemic normalcy (2019), the acute COVID-19 shock (2020), and a disrupted partial recovery (2021–2022). Port closures, lockdowns, and demand volatility created supply chain disruptions that affected countries very differently depending on their infrastructure, trade mix, and position in global shipping networks.

This project addresses one central question: **How did container trade volumes and transport mode patterns shift across 49 OECD and ITF partner economies between 2019 and 2022 — and does a country's liner shipping connectivity predict its freight throughput?**

Understanding this question matters for both policy and logistics planning: if a country's LSCI score (a standardized measure of its integration into global liner shipping networks) is strongly correlated with observed freight volume, then shipping network connectivity is not just a descriptive metric but a meaningful predictor of trade capacity and resilience.

---

## 2. Datasets

Three publicly available datasets are combined in this analysis:

| Dataset | Source | Coverage | Records |
|---|---|---|---|
| Global Container Transportation | Kaggle (datapsych212) | 49 countries, 2019–2022 | 624 rows, 28 columns |
| UNCTAD Liner Shipping Connectivity Index (LSCI) | UNCTAD Data Centre | 191 economies, Q1 2006–Q4 2025 | 14,651 rows |
| Global Shipping Lanes GeoJSON | Zenodo (Benden, 2022) | Worldwide routes (Major/Middle/Minor) | 3 features |

The container dataset reports freight volumes in both Tonnes (T) and Twenty-Foot Equivalent Units (TEU) across Maritime (MAR) and Rail (RAIL) transport modes. TEU is the standard industry unit for container counting, while Tonnes captures bulk weight. LSCI is a quarterly composite index that measures how well each country's ports are connected to the global liner shipping network through vessel calls, shipping lines, services, company presence, and vessel capacity. The shipping lanes GeoJSON provides georeferenced route geometry derived from CIA cartographic sources, classified into Major, Middle, and Minor lane types.

---

## 3. Data Preparation

**Container dataset cleaning.** The raw 624-row dataset was reshaped to keep only the essential columns: country code, country name, year, unit, transport mode, unit multiplier, and observation value. The unit multiplier (0 for no scaling, 3 for thousands) was applied to convert reported values into actual values. Rows with missing transport values were removed. After cleaning, 506 usable rows remained across 44 countries.

**LSCI aggregation.** LSCI is published quarterly. Because the container dataset is annual, each country's quarterly LSCI values were averaged into annual means for 2019 through 2022, yielding one LSCI score per economy per year.

**Country name standardization.** Joining the two datasets required resolving naming inconsistencies. Key mappings included:
- "Korea" → "Republic of Korea"
- "Türkiye" / "Turkiye" → "Türkiye"
- "Russia" → "Russian Federation"
- "Moldova" → "Republic of Moldova"
- "Netherlands" → "Netherlands (Kingdom of the)"

The final joined dataset matched LSCI values for 436 of 506 container rows, covering 35 countries with LSCI data. The remaining 70 rows (9 countries) either lacked LSCI records or are landlocked rail-only reporters for whom LSCI is not applicable.

**Feature engineering.** Key derived features include:
- `actual_value`: raw value × unit multiplier
- `lsci_avg`: annual mean of quarterly LSCI scores
- `change_pct`: (2022 TEU − 2019 TEU) / 2019 TEU × 100, computed in the dashboard for resilience analysis
- `share`: each mode's fraction of total annual TEU volume

---

## 4. Exploratory Data Analysis

EDA (documented in `notebooks/milestone2_supply_chain_eda.ipynb`) covered:

- **Distributions**: TEU and Tonne volumes are highly right-skewed. A log transform reveals the full spread of countries, while the raw scale makes the dominance of the U.S., Korea, and Germany clear.
- **Missing values**: 118 of 624 raw rows have missing transport values, mostly attributable to countries that report only one mode or only one unit. This pattern is not random — it reflects reporting practices, not data corruption.
- **Correlations**: The correlation between average LSCI and total maritime TEU is 0.939 across 35 countries, suggesting a very strong linear relationship in log space.
- **Mode split**: Maritime accounts for ~89–90% of TEU in every year from 2019 to 2022. Rail is significant only in European and Central Asian landlocked corridors (e.g., Germany, Poland, Hungary, Austria).
- **Temporal trends**: Total TEU across all 44 countries: 265.8M (2019) → 256.8M (2020) → 266.6M (2021) → 236.3M (2022). The 2022 decline is partly a coverage artifact — fewer countries reported complete 2022 data — but the partial recovery is nonetheless real.

---

## 5. Key Findings

### Finding 1: Freight throughput is highly concentrated

The top 10 countries by cumulative TEU (2019–2022) account for the majority of observed volume. The United States is the single largest country in the dataset, followed by Korea, Germany, Spain, Japan, the Netherlands, Türkiye, Italy, Belgium, and Canada. This concentration is visible on both the choropleth map and the ranked bar chart. It reflects the dataset's skew toward high-income and European economies — this is an important limitation, not a global truth.

### Finding 2: Maritime dominates — but the aggregate headline is structurally biased

The aggregate headline across all 42 reporting economies shows maritime at 90% of TEU in 2019 and 88% in 2022, with rail at the remaining 10–12%. That number is mathematically correct but misleading. The United States — the single largest country in the dataset by TEU — moves approximately 13 million intermodal containers per year by rail (Association of American Railroads). South Korea, Japan, and Spain also have meaningful rail container traffic. None of those four countries submitted rail data to OECD ITF. Because the largest maritime economies are also among the largest absent rail reporters, their missing rail figures suppress the aggregate rail share.

When the analysis is restricted to the **24 countries that report both maritime and rail data** (a "fair comparison" scope), rail's share roughly doubles — from ~12% to ~22% of TEU. The real finding is not that rail is marginal; it is that **1 in every 5 containers moves by rail among countries that report fully**, and the dataset's reporting structure makes maritime appear more dominant than it is. The modest rail growth trend (10.1% in 2019 to 12.0% in 2022 in the aggregate) is driven primarily by European and Central Asian corridors — Germany, Poland, Hungary, and Austria report the highest rail-to-maritime ratios — but the aggregate trend itself is an artifact of who submits data.

### Finding 3: LSCI connectivity is a strong predictor of maritime throughput

The regression between average LSCI score and total maritime TEU across 33 matched countries produces **R² = 0.882** in a log-log model (slope ≈ 1.5, p < 0.0001). This is the project's core analytical finding: countries that are more deeply integrated into global liner shipping networks handle substantially larger container volumes. The log-log slope of 1.5 means that doubling LSCI connectivity is associated with approximately a **2.8× increase** in maritime TEU — a meaningful superlinear relationship. This is consistent with the idea that high-connectivity ports attract more services, larger vessels, and greater trade demand simultaneously.

This result does not prove causation. Larger economies likely have both larger ports (higher throughput) and more shipping services calling at those ports (higher LSCI). However, the predictive power of LSCI at the country level is strong enough to serve as a useful proxy for freight capacity.

### Finding 4: COVID recovery was uneven

Among 30 countries with both 2019 and 2022 maritime TEU records, **17 recovered to or exceeded their 2019 baseline** and **13 remained below it**. Countries showing positive growth include Azerbaijan (+49%), Lithuania (+49%), Croatia (+27%), Mexico (+17%), Estonia (+16%), France (+11%), and the United States (+7%). Countries remaining below pre-pandemic levels include Georgia (−26%), Greece (−20%), Finland (−11%), Chile (−10%), Albania (−9%), and the United Kingdom (−8%).

The resilience scatter plot shows no meaningful relationship between LSCI score and recovery rate. Using the same predictor (LSCI) on 29 matched countries, Pearson **r = −0.13**, **p = 0.50**, and **R² = 0.017** — connectivity explains under 2% of the variation in recovery. A p-value of 0.50 means that if LSCI and recovery were truly unrelated, a correlation of this magnitude would appear by chance roughly half the time; the null hypothesis of no relationship cannot be rejected. Comparing the two regressions directly — R² = 0.882 for volume, R² = 0.017 for recovery, same predictor — shows that being well-connected to global shipping networks predicted how much a country shipped in normal times but offered no measurable protection against the COVID demand shock. High-connectivity countries did not uniformly recover better than lower-connectivity ones. Recovery was driven by demand-side factors (trade partner recovery, cargo mix, economic stimulus) rather than port infrastructure.

---

## 6. Dashboard Design

The Streamlit dashboard is organized into five tabs:

| Tab | Content |
|---|---|
| Global Map | Choropleth of container volume by country, with shipping lane overlay and ranked bar chart |
| Connectivity vs. Throughput | LSCI vs. maritime TEU scatter plot with OLS regression and R² metric |
| Mode Shift | Stacked bar chart of maritime/rail TEU share, plus country-level mode breakdown by year |
| Country Trends | Multi-select line chart comparing up to 10 countries across 2019–2022 |
| Resilience Analysis | Diverging bar chart of 2019→2022 TEU change, LSCI vs. resilience scatter, detail table |

All filters (measurement unit, transport mode, map year, color scale, shipping lane types) are centralized in the sidebar and propagate to all relevant views. The map uses log color scaling by default to prevent the U.S. from saturating the color range.

---

## 7. Assumptions and Limitations

**Geographic coverage.** The container dataset covers 49 countries (44 after cleaning), published by the **OECD International Transport Forum (ITF)** under dataset `OECD.ITF:DSD_TRENDS@DF_TRENDSCONT`. The regional breakdown is: 37 European, 7 Asian (Japan, Korea, Israel, Armenia, Azerbaijan, Georgia, Kazakhstan), 4 American (USA, Canada, Mexico, Chile), and 1 Oceanian (New Zealand). Although European countries dominate by count, the United States, Korea, and Japan top the dataset by total TEU volume. Major maritime economies including China, Singapore, India, Brazil, and the UAE are entirely absent. The dataset represents roughly **49 of the world's ~195 trading nations**, and the choropleth should not be interpreted as a complete picture of world freight.

**LSCI join coverage.** Only 35 of 44 container countries have LSCI matches. Nine countries — mostly landlocked or with rail-only records — are excluded from the connectivity regression. These are not missing at random: landlocked countries with rail-only records have no LSCI by design, since LSCI is a maritime metric.

**Correlational regression.** The R² = 0.882 result is a cross-sectional association, not a causal estimate. Higher LSCI and higher TEU likely share common drivers (economic size, geographic position, port investment). The regression cannot determine whether improving connectivity would directly increase throughput.

**Temporal coverage.** The 2022 data are less complete than 2019–2021 — 117 records in 2022 versus 134 in 2019. Some apparent 2022 declines may reflect reporting lags rather than genuine volume drops.

**Shipping lanes are contextual.** The GeoJSON provides route geometry but no route-level volume data. The map shows where shipping lanes run, not how much cargo flows through each lane or port.

---

## 8. Conclusion

This project demonstrates that maritime container throughput during 2019–2022 was concentrated, mode structure remained overwhelmingly maritime, and liner shipping connectivity (LSCI) is a strong predictor of freight volume at the country level. The dashboard turns these findings into an interactive tool that allows users to explore the choropleth map with shipping lane context, examine the connectivity-throughput regression, compare country-level time trends, and assess pandemic resilience patterns.

The central finding — that LSCI explains 88% of the variance in maritime TEU across matched countries — suggests that shipping network integration is not merely a descriptive characteristic of well-connected ports but a meaningful marker of trade capacity. Future work could extend this analysis to port-level data, incorporate demand-side variables (GDP, trade openness), or use panel regression to test whether increases in LSCI over time precede increases in throughput.
