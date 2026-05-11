"""
European & Trans-Regional Container Trade Dashboard
CS 4379G Final Project — Supply Chain and Shipping Route Analysis
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats


st.set_page_config(
    page_title="Container Trade Dashboard",
    page_icon="🚢",
    layout="wide",
)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
LANES_PATH = ROOT / "data" / "raw" / "Shipping-Lanes-main" / "data" / "Shipping_Lanes_v1.geojson"

MODE_LABELS = {"MAR": "Maritime", "RAIL": "Rail"}
LANE_COLORS = {"Major": "#0f172a", "Middle": "#475569", "Minor": "#94a3b8"}
UNIT_OPTIONS = {"TEU": "TEU", "T (Tonnes)": "T"}
MAP_COLOR_SCALE = "Blues"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_DIR / "container_lsci_joined.csv")
    df["year"] = df["year"].astype(int)
    df["actual_value"] = pd.to_numeric(df["actual_value"], errors="coerce")
    df["lsci_avg"] = pd.to_numeric(df["lsci_avg"], errors="coerce")
    df["mode_label"] = df["mode"].map(MODE_LABELS).fillna(df["mode"])
    return df


@st.cache_data
def load_lanes():
    if not LANES_PATH.exists():
        return []
    with open(LANES_PATH, "r", encoding="utf-8") as f:
        geojson = json.load(f)
    return geojson.get("features", [])


def compact_number(value):
    if pd.isna(value):
        return "N/A"
    if abs(value) >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f}B"
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:,.0f}"


def add_shipping_lanes(fig, features, selected_types):
    for feature in features:
        lane_type = feature.get("properties", {}).get("Type", "Lane")
        if lane_type not in selected_types:
            continue
        geometry = feature.get("geometry", {})
        if geometry.get("type") == "MultiLineString":
            lines = geometry.get("coordinates", [])
        elif geometry.get("type") == "LineString":
            lines = [geometry.get("coordinates", [])]
        else:
            continue
        lon, lat = [], []
        for line in lines:
            for point in line:
                lon.append(point[0])
                lat.append(point[1])
            lon.append(None)
            lat.append(None)
        fig.add_trace(
            go.Scattergeo(
                lon=lon,
                lat=lat,
                mode="lines",
                name=f"{lane_type} shipping lanes",
                line=dict(
                    width={"Major": 1.2, "Middle": 0.8, "Minor": 0.45}.get(lane_type, 0.7),
                    color=LANE_COLORS.get(lane_type, "#64748b"),
                ),
                opacity={"Major": 0.55, "Middle": 0.35, "Minor": 0.2}.get(lane_type, 0.35),
                hoverinfo="skip",
                showlegend=True,
            )
        )


def build_map(map_data, unit_label, color_scale, show_lanes, lane_types, lane_features):
    map_data = map_data.copy()
    map_data["color_value"] = map_data["actual_value"]
    map_data["volume_label"] = map_data["actual_value"].map(lambda v: f"{v:,.0f} {unit_label}")

    if color_scale == "Log":
        map_data["color_value"] = np.log10(map_data["actual_value"].clip(lower=0) + 1)
        colorbar_title = f"log₁₀({unit_label} + 1)"
    else:
        colorbar_title = unit_label

    fig = go.Figure(
        go.Choropleth(
            locations=map_data["country_code"],
            z=map_data["color_value"],
            locationmode="ISO-3",
            text=map_data["country_name"],
            customdata=np.stack(
                [
                    map_data["country_code"],
                    map_data["volume_label"],
                    map_data["lsci_avg"].round(1).fillna("No LSCI match"),
                ],
                axis=-1,
            ),
            colorscale=MAP_COLOR_SCALE,
            marker_line_color="white",
            marker_line_width=0.6,
            colorbar=dict(title=colorbar_title, thickness=14),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "ISO-3: %{customdata[0]}<br>"
                "Volume: %{customdata[1]}<br>"
                "Avg. LSCI: %{customdata[2]}"
                "<extra></extra>"
            ),
        )
    )

    if show_lanes:
        add_shipping_lanes(fig, lane_features, lane_types)

    fig.update_geos(
        projection_type="natural earth",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#64748b",
        showland=True,
        landcolor="#f8fafc",
        showocean=True,
        oceancolor="#dbeafe",
        showcountries=True,
        countrycolor="#cbd5e1",
        lataxis_range=[-60, 85],
    )
    fig.update_layout(
        height=610,
        margin=dict(l=0, r=0, t=16, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=0.01, xanchor="left", x=0.01),
    )
    return fig


# ── Load data ──────────────────────────────────────────────────────────────────
df = load_data()
lane_features = load_lanes()

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("🚢 Maritime and Rail Integration: Container Flow Shifts Across 49 Economies (2019–2022)")
st.markdown(
    "Analyzing container trade volumes, transport mode patterns, and liner shipping "
    "connectivity across **49 economies** sourced from the OECD International Transport Forum — "
    "37 European, 7 Asian (including Japan and Korea), 4 American (USA, Canada, Mexico, Chile), "
    "and 1 Oceanian (New Zealand) — during the COVID-19 disruption and recovery period "
    "**(2019 – 2022)**."
)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Dashboard Controls")

    unit_label = st.selectbox("Measurement unit", list(UNIT_OPTIONS.keys()), index=0)
    unit = UNIT_OPTIONS[unit_label]

    selected_modes = st.multiselect(
        "Transport mode",
        options=["MAR", "RAIL"],
        default=["MAR", "RAIL"],
        format_func=lambda v: MODE_LABELS.get(v, v),
    )

    map_period = st.selectbox(
        "Map year",
        ["2019-2022 total", "2022", "2021", "2020", "2019"],
        index=0,
    )

    color_scale = st.radio("Map color scale", ["Log", "Linear"], horizontal=True)

    show_lanes = st.checkbox("Show shipping lanes", value=True)
    lane_types = st.multiselect(
        "Lane types",
        options=["Major", "Middle", "Minor"],
        default=["Major", "Middle"],
        disabled=not show_lanes,
    )

    st.divider()
    st.caption(
        "**Data sources**\n\n"
        "• Global Container Transportation Dataset (Kaggle)\n\n"
        "• UNCTAD Liner Shipping Connectivity Index\n\n"
        "• Global Shipping Lanes GeoJSON (Zenodo)"
    )

# ── Derived filters ─────────────────────────────────────────────────────────────
base_filtered = df[(df["unit"] == unit) & (df["mode"].isin(selected_modes))].copy()

if map_period == "2019-2022 total":
    map_filtered = base_filtered
    map_years = [2019, 2020, 2021, 2022]
    map_title = f"{unit_label} volume by country, 2019–2022 total"
else:
    selected_year = int(map_period)
    map_filtered = base_filtered[base_filtered["year"] == selected_year]
    map_years = [selected_year]
    map_title = f"{unit_label} volume by country, {selected_year}"

map_data = (
    map_filtered.groupby(["country_code", "country_name"], as_index=False)
    .agg(actual_value=("actual_value", "sum"), lsci_avg=("lsci_avg", "mean"))
    .sort_values("actual_value", ascending=False)
)

coverage_count = map_data["country_code"].nunique()
lsci_by_country = (
    df[
        (df["country_name"].isin(map_data["country_name"]))
        & (df["year"].isin(map_years))
        & (df["lsci_avg"].notna())
    ][["country_name", "year", "lsci_avg"]]
    .drop_duplicates()
    .groupby("country_name")["lsci_avg"]
    .mean()
)
lsci_coverage = len(lsci_by_country)

# ── KPI row ─────────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("Countries in View", f"{coverage_count}")
k2.metric("Total Volume", f"{compact_number(map_data['actual_value'].sum())} {unit_label}")
k3.metric("Countries with LSCI", f"{lsci_coverage}")
k4.metric(
    "Avg. Country LSCI",
    f"{lsci_by_country.mean():.1f}" if not lsci_by_country.empty else "N/A",
)
st.caption(
    "Avg. Country LSCI is the unweighted mean across visible countries. "
    "Log color scale is recommended for the map — the U.S., Korea, and Germany "
    "otherwise dominate the linear color range."
)

# ── Tabs ────────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "🗺️ Global Map",
        "📈 Connectivity vs. Throughput",
        "🔀 Mode Shift",
        "📊 Country Trends",
        "💪 Resilience Analysis",
    ]
)

# ── Tab 1: Global Map ────────────────────────────────────────────────────────────
with tab1:
    st.subheader(map_title)
    st.caption(
        "Choropleth shading uses ISO-3 country codes. Hover over any country for its "
        "volume and average LSCI. Shipping lane geometry is overlaid in dark blue/grey."
    )
    if map_data.empty:
        st.warning("No records match the current filters.")
    else:
        st.plotly_chart(
            build_map(map_data, unit_label, color_scale, show_lanes, lane_types, lane_features),
            use_container_width=True,
        )
        top_map = map_data.head(12).sort_values("actual_value")
        fig_rank = px.bar(
            top_map,
            x="actual_value",
            y="country_name",
            orientation="h",
            color="actual_value",
            color_continuous_scale=MAP_COLOR_SCALE,
            labels={"actual_value": f"Volume ({unit_label})", "country_name": ""},
            title="Top 12 countries — current filter",
        )
        fig_rank.update_layout(
            height=430, showlegend=False, margin=dict(l=0, r=0, t=45, b=0),
            plot_bgcolor="white",
        )
        fig_rank.update_xaxes(showgrid=True, gridcolor="#e2e8f0")
        st.plotly_chart(fig_rank, use_container_width=True)

# ── Tab 2: Connectivity vs. Throughput ──────────────────────────────────────────
with tab2:
    st.subheader("LSCI Connectivity vs. Maritime Throughput")
    st.markdown(
        "Each point is one country. LSCI (Liner Shipping Connectivity Index) measures "
        "integration into global liner shipping networks. The regression tests whether "
        "connectivity predicts freight volume."
    )

    scatter = (
        df[(df["unit"] == "TEU") & (df["mode"] == "MAR") & df["lsci_avg"].notna()]
        .groupby("country_name", as_index=False)
        .agg(total_teu=("actual_value", "sum"), avg_lsci=("lsci_avg", "mean"))
    )
    scatter = scatter[(scatter["total_teu"] > 0) & (scatter["avg_lsci"] > 0)].copy()

    scatter_scale = st.radio("Scatter axis scale", ["Log-log", "Linear"], horizontal=True)

    if scatter_scale == "Log-log":
        x_model = np.log10(scatter["avg_lsci"])
        y_model = np.log10(scatter["total_teu"])
        slope, intercept, r_value, p_value, _ = stats.linregress(x_model, y_model)
        axis_labels = {
            "avg_lsci": "Average LSCI Score (log scale)",
            "total_teu": "Total Maritime TEU 2019–2022 (log scale)",
        }
        title = "Connectivity vs. throughput — log-log regression"
        log_x, log_y = True, True
    else:
        slope, intercept, r_value, p_value, _ = stats.linregress(
            scatter["avg_lsci"], scatter["total_teu"]
        )
        axis_labels = {
            "avg_lsci": "Average LSCI Score",
            "total_teu": "Total Maritime TEU 2019–2022",
        }
        title = "Connectivity vs. throughput — linear regression"
        log_x, log_y = False, False

    r_squared = r_value**2

    r1, r2, r3 = st.columns(3)
    r1.metric("R² (regression fit)", f"{r_squared:.3f}")
    r2.metric("p-value", f"{p_value:.4f}" if p_value >= 0.0001 else "< 0.0001")
    r3.metric("Countries in regression", f"{len(scatter)}")

    fig_scatter = px.scatter(
        scatter,
        x="avg_lsci",
        y="total_teu",
        size="total_teu",
        size_max=42,
        hover_name="country_name",
        hover_data={"total_teu": ":,.0f", "avg_lsci": ":.2f"},
        labels=axis_labels,
        title=title,
        opacity=0.75,
        log_x=log_x,
        log_y=log_y,
        trendline="ols",
        trendline_color_override="#dc2626",
    )
    fig_scatter.update_layout(
        height=620,
        plot_bgcolor="white",
        margin=dict(l=0, r=0, t=60, b=0),
    )
    fig_scatter.update_xaxes(showgrid=True, gridcolor="#e2e8f0")
    fig_scatter.update_yaxes(showgrid=True, gridcolor="#e2e8f0")
    st.plotly_chart(fig_scatter, use_container_width=True)

    if r_squared >= 0.8:
        st.success(
            f"**Strong fit** — R² = {r_squared:.3f}. Countries with higher LSCI scores "
            "handle substantially larger maritime container volumes, consistent with the "
            "hypothesis that shipping network connectivity is a strong predictor of "
            "freight throughput."
        )
    elif r_squared >= 0.5:
        st.info(f"**Moderate fit** — R² = {r_squared:.3f}.")
    else:
        st.warning(f"**Weak fit** — R² = {r_squared:.3f}.")

# ── Tab 3: Mode Shift ─────────────────────────────────────────────────────────────
with tab3:
    st.subheader("Transport Mode Shift (2019–2022)")
    st.markdown(
        "Maritime transport dominates container movement across all countries in this dataset. "
        "Rail accounts for a small but growing share, primarily in European and Central Asian corridors."
    )

    mode_df = (
        df[df["unit"] == "TEU"]
        .groupby(["year", "mode", "mode_label"], as_index=False)["actual_value"]
        .sum()
    )
    totals = mode_df.groupby("year")["actual_value"].transform("sum")
    mode_df["share"] = mode_df["actual_value"] / totals * 100
    mode_df["share_label"] = mode_df["share"].map(lambda v: f"{v:.1f}%")

    view = st.radio("Chart view", ["Share of TEU", "Absolute TEU"], horizontal=True)

    if view == "Share of TEU":
        fig_mode = px.bar(
            mode_df,
            x="year",
            y="share",
            color="mode_label",
            text="share_label",
            barmode="stack",
            labels={"year": "Year", "share": "Share of TEU volume (%)", "mode_label": "Mode"},
            color_discrete_map={"Maritime": "#2563eb", "Rail": "#f97316"},
            title="Maritime remains dominant; rail's share grows modestly to ~12% by 2022",
        )
        fig_mode.update_yaxes(range=[0, 100], ticksuffix="%")
    else:
        fig_mode = px.bar(
            mode_df,
            x="year",
            y="actual_value",
            color="mode_label",
            barmode="group",
            text_auto=".2s",
            labels={"year": "Year", "actual_value": "TEU volume", "mode_label": "Mode"},
            color_discrete_map={"Maritime": "#2563eb", "Rail": "#f97316"},
            title="Total TEU volume by transport mode, 2019–2022",
        )

    fig_mode.update_layout(height=540, plot_bgcolor="white", margin=dict(l=0, r=0, t=60, b=0))
    fig_mode.update_xaxes(type="category", showgrid=False)
    fig_mode.update_yaxes(showgrid=True, gridcolor="#e2e8f0")
    st.plotly_chart(fig_mode, use_container_width=True)

    # Per-country mode breakdown
    st.markdown("#### Country-level mode breakdown")
    st.caption("Select a year to see how each country's TEU volume splits between modes.")
    mode_year = st.selectbox("Year", [2019, 2020, 2021, 2022], index=3, key="mode_year")
    country_mode = (
        df[(df["unit"] == "TEU") & (df["year"] == mode_year)]
        .groupby(["country_name", "mode_label"], as_index=False)["actual_value"]
        .sum()
    )
    country_totals = country_mode.groupby("country_name")["actual_value"].sum()
    top_countries = country_totals.nlargest(15).index.tolist()
    country_mode_top = country_mode[country_mode["country_name"].isin(top_countries)]
    country_mode_top = country_mode_top.merge(
        country_totals.rename("total"), left_on="country_name", right_index=True
    ).sort_values("total", ascending=True)

    fig_country_mode = px.bar(
        country_mode_top,
        x="actual_value",
        y="country_name",
        color="mode_label",
        orientation="h",
        barmode="stack",
        labels={"actual_value": "TEU", "country_name": "", "mode_label": "Mode"},
        color_discrete_map={"Maritime": "#2563eb", "Rail": "#f97316"},
        title=f"Top 15 countries by TEU mode breakdown — {mode_year}",
    )
    fig_country_mode.update_layout(
        height=520, plot_bgcolor="white", margin=dict(l=0, r=0, t=60, b=0)
    )
    fig_country_mode.update_xaxes(showgrid=True, gridcolor="#e2e8f0")
    st.plotly_chart(fig_country_mode, use_container_width=True)

# ── Tab 4: Country Trends ─────────────────────────────────────────────────────────
with tab4:
    st.subheader("Country Volume Trends (2019–2022)")
    st.caption(
        "Select up to 10 countries to compare. The sidebar unit and mode filters apply here too."
    )

    trend_source = df[(df["unit"] == unit) & (df["mode"].isin(selected_modes))].copy()
    default_countries = (
        trend_source.groupby("country_name")["actual_value"]
        .sum()
        .nlargest(6)
        .index.tolist()
    )
    selected_countries = st.multiselect(
        "Countries to compare",
        options=sorted(trend_source["country_name"].dropna().unique()),
        default=default_countries,
        max_selections=10,
    )

    if selected_countries:
        trend = (
            trend_source[trend_source["country_name"].isin(selected_countries)]
            .groupby(["country_name", "year"], as_index=False)["actual_value"]
            .sum()
        )
        fig_trend = px.line(
            trend,
            x="year",
            y="actual_value",
            color="country_name",
            markers=True,
            labels={
                "year": "Year",
                "actual_value": f"Volume ({unit_label})",
                "country_name": "Country",
            },
            title="Container volume trajectories during disruption and recovery",
        )
        fig_trend.update_layout(
            height=560, plot_bgcolor="white", margin=dict(l=0, r=0, t=60, b=0)
        )
        fig_trend.update_xaxes(dtick=1, showgrid=False)
        fig_trend.update_yaxes(showgrid=True, gridcolor="#e2e8f0")
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("Select at least one country to display trends.")

# ── Tab 5: Resilience Analysis ────────────────────────────────────────────────────
with tab5:
    st.subheader("COVID-19 Resilience: 2022 vs. 2019 TEU Recovery")
    st.markdown(
        "Which countries recovered their pre-pandemic container volumes by 2022? "
        "Countries are classified as **Recovered** (2022 TEU ≥ 2019 TEU) or "
        "**Below pre-pandemic** (2022 TEU < 2019 TEU). Only countries with both "
        "2019 and 2022 TEU records are included."
    )

    teu_pivot = (
        df[(df["unit"] == "TEU") & (df["mode"] == "MAR")]
        .groupby(["country_name", "country_code", "year"], as_index=False)["actual_value"]
        .sum()
        .pivot_table(index=["country_name", "country_code"], columns="year", values="actual_value")
        .reset_index()
    )

    has_both = teu_pivot[[2019, 2022]].notna().all(axis=1)
    resilience = teu_pivot[has_both].copy()
    resilience["change_pct"] = (resilience[2022] - resilience[2019]) / resilience[2019] * 100
    resilience["status"] = resilience["change_pct"].apply(
        lambda x: "Recovered" if x >= 0 else "Below pre-pandemic"
    )
    resilience = resilience.sort_values("change_pct", ascending=True)

    recovered_count = (resilience["status"] == "Recovered").sum()
    below_count = (resilience["status"] == "Below pre-pandemic").sum()
    median_change = resilience["change_pct"].median()

    rc1, rc2, rc3 = st.columns(3)
    rc1.metric("Recovered (≥ 2019 level)", str(recovered_count))
    rc2.metric("Below pre-pandemic", str(below_count))
    rc3.metric("Median change 2019→2022", f"{median_change:+.1f}%")

    # Waterfall / diverging bar chart
    color_map = {"Recovered": "#16a34a", "Below pre-pandemic": "#dc2626"}
    fig_resil = px.bar(
        resilience,
        x="change_pct",
        y="country_name",
        color="status",
        orientation="h",
        color_discrete_map=color_map,
        custom_data=["country_code", 2019, 2022],
        labels={
            "change_pct": "Change in Maritime TEU (%) 2019→2022",
            "country_name": "",
            "status": "Recovery status",
        },
        title="Maritime TEU recovery by country: 2022 vs. 2019 baseline",
    )
    fig_resil.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Change: %{x:.1f}%<br>"
            "2019 TEU: %{customdata[1]:,.0f}<br>"
            "2022 TEU: %{customdata[2]:,.0f}"
            "<extra></extra>"
        )
    )
    fig_resil.add_vline(x=0, line_width=1.5, line_color="#334155")
    fig_resil.update_layout(
        height=max(380, len(resilience) * 22 + 80),
        plot_bgcolor="white",
        margin=dict(l=0, r=0, t=60, b=0),
    )
    fig_resil.update_xaxes(showgrid=True, gridcolor="#e2e8f0", ticksuffix="%")
    st.plotly_chart(fig_resil, use_container_width=True)

    # Scatter: LSCI vs recovery
    st.markdown("#### Does connectivity predict resilience?")
    st.caption(
        "Countries with higher average LSCI scores may have better-networked ports that "
        "absorbed or rebounded from COVID disruption more effectively."
    )
    resil_lsci = resilience.merge(
        df[df["lsci_avg"].notna()]
        .groupby("country_name", as_index=False)["lsci_avg"]
        .mean(),
        on="country_name",
        how="left",
    ).dropna(subset=["lsci_avg"])

    fig_resil_scatter = px.scatter(
        resil_lsci,
        x="lsci_avg",
        y="change_pct",
        color="status",
        hover_name="country_name",
        hover_data={"change_pct": ":.1f", "lsci_avg": ":.2f"},
        color_discrete_map=color_map,
        labels={
            "lsci_avg": "Average LSCI Score (2019–2022)",
            "change_pct": "TEU change 2019→2022 (%)",
            "status": "Recovery status",
        },
        title="LSCI connectivity vs. pandemic resilience (maritime TEU)",
    )
    fig_resil_scatter.add_hline(y=0, line_width=1.2, line_dash="dot", line_color="#475569")
    fig_resil_scatter.update_layout(
        height=480,
        plot_bgcolor="white",
        margin=dict(l=0, r=0, t=60, b=0),
    )
    fig_resil_scatter.update_xaxes(showgrid=True, gridcolor="#e2e8f0")
    fig_resil_scatter.update_yaxes(showgrid=True, gridcolor="#e2e8f0", ticksuffix="%")
    st.plotly_chart(fig_resil_scatter, use_container_width=True)

    # Summary table
    st.markdown("#### Country detail table")
    display_cols = {
        "country_name": "Country",
        "country_code": "ISO-3",
        2019: "2019 Maritime TEU",
        2022: "2022 Maritime TEU",
        "change_pct": "Change (%)",
        "status": "Status",
    }
    display_df = resilience[list(display_cols.keys())].rename(columns=display_cols)
    display_df["Change (%)"] = display_df["Change (%)"].map(lambda v: f"{v:+.1f}%")
    display_df["2019 Maritime TEU"] = display_df["2019 Maritime TEU"].map(lambda v: f"{v:,.0f}")
    display_df["2022 Maritime TEU"] = display_df["2022 Maritime TEU"].map(lambda v: f"{v:,.0f}")
    st.dataframe(
        display_df.sort_values("Change (%)", ascending=False).reset_index(drop=True),
        use_container_width=True,
        hide_index=True,
    )
