import os

import matplotlib.pyplot as plt
import mysql.connector
import pandas as pd
import streamlit as st

from ai import generate_llm_report


DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "shivammaurya"),
    "database": os.getenv("DB_NAME", "ai_bi_reports"),
}


st.set_page_config(
    page_title="AI BI Command Center",
    page_icon="BI",
    layout="wide",
)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Source+Serif+4:wght@500;700&display=swap');

    :root {
        --ink: #17211b;
        --muted: #627063;
        --paper: #fbf6ea;
        --panel: rgba(255, 252, 242, 0.86);
        --line: rgba(23, 33, 27, 0.12);
        --accent: #d87931;
        --accent-dark: #8f3f1d;
        --sage: #6f8d69;
    }

    .stApp {
        color: var(--ink);
        background:
            radial-gradient(circle at 12% 10%, rgba(216, 121, 49, 0.18), transparent 28rem),
            radial-gradient(circle at 85% 5%, rgba(111, 141, 105, 0.25), transparent 26rem),
            linear-gradient(135deg, #fbf6ea 0%, #eef1df 48%, #f8ead6 100%);
    }

    h1, h2, h3, [data-testid="stMetricValue"] {
        font-family: "Space Grotesk", sans-serif;
        letter-spacing: -0.035em;
    }

    p, label, div, span {
        font-family: "Source Serif 4", serif;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(23, 33, 27, 0.96), rgba(48, 63, 45, 0.96));
    }

    section[data-testid="stSidebar"] * {
        color: #fff8ea !important;
    }

    .hero {
        border: 1px solid var(--line);
        border-radius: 28px;
        padding: 2.2rem;
        margin-bottom: 1.25rem;
        background:
            linear-gradient(130deg, rgba(255, 252, 242, 0.96), rgba(247, 225, 194, 0.72)),
            repeating-linear-gradient(45deg, rgba(23,33,27,0.04) 0 1px, transparent 1px 13px);
        box-shadow: 0 22px 70px rgba(90, 60, 35, 0.16);
    }

    .hero-kicker {
        color: var(--accent-dark);
        font-family: "Space Grotesk", sans-serif;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    .hero-title {
        color: var(--ink);
        font-family: "Space Grotesk", sans-serif;
        font-size: clamp(2.2rem, 5vw, 4.9rem);
        font-weight: 700;
        letter-spacing: -0.07em;
        line-height: 0.92;
        margin: 0.35rem 0 0.8rem;
    }

    .hero-copy {
        color: var(--muted);
        font-size: 1.12rem;
        max-width: 780px;
    }

    .metric-card {
        border: 1px solid var(--line);
        border-radius: 22px;
        padding: 1.1rem 1.2rem;
        background: var(--panel);
        box-shadow: 0 14px 36px rgba(67, 50, 28, 0.10);
    }

    .metric-label {
        color: var(--muted);
        font-family: "Space Grotesk", sans-serif;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.10em;
        text-transform: uppercase;
    }

    .metric-value {
        color: var(--ink);
        font-family: "Space Grotesk", sans-serif;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.05em;
        margin-top: 0.35rem;
    }

    .metric-note {
        color: var(--accent-dark);
        font-size: 0.92rem;
        margin-top: 0.2rem;
    }

    .insight-card {
        border-left: 5px solid var(--accent);
        border-radius: 18px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.75rem;
        background: rgba(255, 252, 242, 0.78);
    }

    .small-caption {
        color: var(--muted);
        font-size: 0.92rem;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 18px;
        overflow: hidden;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.35rem;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 999px;
        background: rgba(255, 252, 242, 0.62);
        border: 1px solid var(--line);
        padding: 0.6rem 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_conn():
    return mysql.connector.connect(**DB_CONFIG)


@st.cache_data(ttl=60)
def load_table(name):
    conn = get_conn()
    return pd.read_sql(f"SELECT * FROM {name}", conn)


def load_sales():
    df = load_table("sales_data").copy()
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    return df


def money(value):
    return f"${value:,.0f}"


def number(value):
    return f"{value:,.0f}"


def metric_card(label, value, note):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_filters(df, selected_regions, selected_products, selected_channels, date_range):
    start_date, end_date = date_range
    mask = (
        df["region"].isin(selected_regions)
        & df["product"].isin(selected_products)
        & df["channel"].isin(selected_channels)
        & (df["sale_date"] >= pd.to_datetime(start_date))
        & (df["sale_date"] <= pd.to_datetime(end_date))
    )
    return df.loc[mask].copy()


def plot_bar(series, title, color="#d87931"):
    fig, ax = plt.subplots(figsize=(8, 4))
    series.plot(kind="bar", ax=ax, color=color)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Revenue")
    ax.grid(axis="y", alpha=0.18)
    fig.tight_layout()
    return fig


def plot_line(series, title):
    fig, ax = plt.subplots(figsize=(9, 4))
    series.plot(ax=ax, color="#6f8d69", linewidth=3, marker="o", markersize=4)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Revenue")
    ax.grid(alpha=0.18)
    fig.tight_layout()
    return fig


def render_hero():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">AI BI Command Center</div>
            <div class="hero-title">Turn raw sales into boardroom-ready decisions.</div>
            <div class="hero-copy">
                Filter the business, inspect revenue patterns, compare performance segments,
                and generate an executive AI report from the same live dataset.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(df):
    st.sidebar.title("Control Panel")
    page = st.sidebar.radio(
        "Workspace",
        ["Command Dashboard", "AI Report Studio"],
    )

    st.sidebar.divider()
    st.sidebar.subheader("Dataset Filters")

    selected_regions = st.sidebar.multiselect(
        "Regions",
        sorted(df["region"].unique()),
        default=sorted(df["region"].unique()),
    )
    selected_products = st.sidebar.multiselect(
        "Products",
        sorted(df["product"].unique()),
        default=sorted(df["product"].unique()),
    )
    selected_channels = st.sidebar.multiselect(
        "Channels",
        sorted(df["channel"].unique()),
        default=sorted(df["channel"].unique()),
    )
    date_range = st.sidebar.date_input(
        "Sales Date Window",
        value=(df["sale_date"].min().date(), df["sale_date"].max().date()),
        min_value=df["sale_date"].min().date(),
        max_value=df["sale_date"].max().date(),
    )

    if len(date_range) != 2:
        date_range = (df["sale_date"].min().date(), df["sale_date"].max().date())

    st.sidebar.divider()
    st.sidebar.caption(f"Loaded {number(len(df))} sales rows from MySQL.")

    return page, selected_regions, selected_products, selected_channels, date_range


def render_dashboard(df, insights):
    render_hero()

    if df.empty:
        st.warning("No records match the current filters. Widen the filter selection to continue.")
        return

    total_sales = df["sales_amount"].sum()
    total_profit = df["profit"].sum()
    orders = len(df)
    avg_order = df["sales_amount"].mean()
    margin = (total_profit / total_sales * 100) if total_sales else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Revenue", money(total_sales), f"{orders} filtered orders")
    with c2:
        metric_card("Profit", money(total_profit), f"{margin:.1f}% margin")
    with c3:
        metric_card("Average Order", money(avg_order), "Mean order value")
    with c4:
        metric_card("Units Sold", number(df["quantity"].sum()), "Across selected sales")

    st.write("")
    tab_trends, tab_segments, tab_insights, tab_records = st.tabs(
        ["Revenue Trends", "Segment Explorer", "AI Signals", "Data Lab"]
    )

    with tab_trends:
        left, right = st.columns([1.4, 1])
        monthly = df.groupby(df["sale_date"].dt.to_period("M"))["sales_amount"].sum()
        monthly.index = monthly.index.astype(str)
        daily = df.groupby("sale_date")["sales_amount"].sum().rolling(7).mean().dropna()

        with left:
            st.pyplot(plot_line(monthly, "Monthly Revenue Rhythm"))
        with right:
            st.subheader("Trend Snapshot")
            best_month = monthly.idxmax()
            best_value = monthly.max()
            st.markdown(
                f"""
                <div class="insight-card">
                    <b>Peak month:</b> {best_month}<br>
                    <b>Revenue:</b> {money(best_value)}<br>
                    <span class="small-caption">Use this as the anchor period for your AI report.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.line_chart(daily)

    with tab_segments:
        left, right = st.columns(2)
        by_region = df.groupby("region")["sales_amount"].sum().sort_values(ascending=False)
        by_product = df.groupby("product")["sales_amount"].sum().sort_values(ascending=False)
        by_channel = df.groupby("channel")["sales_amount"].sum().sort_values(ascending=False)

        with left:
            st.pyplot(plot_bar(by_region, "Revenue by Region", "#8f3f1d"))
            st.pyplot(plot_bar(by_channel, "Revenue by Channel", "#6f8d69"))
        with right:
            st.pyplot(plot_bar(by_product, "Revenue by Product", "#d87931"))
            segment = st.selectbox("Inspect one product", by_product.index.tolist())
            segment_df = df[df["product"] == segment]
            st.dataframe(
                segment_df.groupby(["region", "channel"], as_index=False)
                .agg(
                    revenue=("sales_amount", "sum"),
                    profit=("profit", "sum"),
                    orders=("id", "count"),
                )
                .sort_values("revenue", ascending=False),
                width="stretch",
            )

    with tab_insights:
        st.subheader("Stored AI Insights")
        cols = st.columns(2)
        for index, row in insights.head(6).iterrows():
            with cols[index % 2]:
                st.markdown(
                    f"""
                    <div class="insight-card">
                        <b>Signal #{index + 1}</b><br>
                        {row["insight_text"]}<br>
                        <span class="small-caption">Confidence: {row["confidence_score"]}%</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with tab_records:
        st.subheader("Explore Filtered Records")
        search = st.text_input("Search customer, product, region, or channel")
        display_df = df.copy()
        if search:
            search_mask = display_df.astype(str).apply(
                lambda col: col.str.contains(search, case=False, na=False)
            ).any(axis=1)
            display_df = display_df[search_mask]

        sort_col = st.selectbox(
            "Sort by",
            ["sale_date", "sales_amount", "profit", "quantity"],
            index=1,
        )
        display_df = display_df.sort_values(sort_col, ascending=False)

        st.dataframe(display_df.head(200), width="stretch", height=420)
        st.download_button(
            "Download filtered CSV",
            display_df.to_csv(index=False),
            file_name="filtered_sales_data.csv",
            mime="text/csv",
        )


def render_report_studio(df):
    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">AI Report Studio</div>
            <div class="hero-title">Shape the question before the model writes.</div>
            <div class="hero-copy">
                Preview the selected business slice, then ask Gemini to draft a structured
                executive report from the filtered records.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if df.empty:
        st.warning("No records match the current filters. Adjust the sidebar filters before generating a report.")
        return

    left, right = st.columns([1, 1.2])

    with left:
        st.subheader("Report Controls")
        mode = st.radio("Timeline Mode", ["Use sidebar filters", "Quick range", "Custom range"])

        if mode == "Quick range":
            quick = st.selectbox("Quick Period", ["Last 7 Days", "Last 30 Days", "Last 90 Days", "Last 180 Days"])
            days_map = {
                "Last 7 Days": 7,
                "Last 30 Days": 30,
                "Last 90 Days": 90,
                "Last 180 Days": 180,
            }
            end_date = df["sale_date"].max()
            start_date = end_date - pd.Timedelta(days=days_map[quick])
        elif mode == "Custom range":
            start_date = st.date_input("Start Date", df["sale_date"].min().date())
            end_date = st.date_input("End Date", df["sale_date"].max().date())
            start_date = pd.to_datetime(start_date)
            end_date = pd.to_datetime(end_date)
        else:
            start_date = df["sale_date"].min()
            end_date = df["sale_date"].max()

        report_df = df[
            (df["sale_date"] >= pd.to_datetime(start_date))
            & (df["sale_date"] <= pd.to_datetime(end_date))
        ].copy()

        st.selectbox(
            "Report Emphasis",
            ["Executive summary", "Revenue growth", "Profitability", "Regional performance"],
            help="This is a presentation cue for you. The current AI prompt uses the selected data slice.",
        )

    with right:
        st.subheader("Preview Before Generation")
        c1, c2, c3 = st.columns(3)
        with c1:
            metric_card("Rows", number(len(report_df)), "Records selected")
        with c2:
            metric_card("Revenue", money(report_df["sales_amount"].sum()), "Selected range")
        with c3:
            metric_card("Profit", money(report_df["profit"].sum()), "Selected range")

        st.dataframe(report_df.head(12), width="stretch", height=260)

    if st.button("Generate Executive AI Report", type="primary", width="stretch"):
        if report_df.empty:
            st.error("No data in selected time range.")
        else:
            with st.spinner("Gemini is analyzing the selected business slice..."):
                report_text = generate_llm_report(report_df, start_date, end_date)

            st.subheader("Generated Executive Report")
            st.text_area("Report Output", report_text, height=520)
            st.download_button(
                "Download Report",
                data=report_text,
                file_name="ai_llm_business_report.txt",
                mime="text/plain",
            )


sales_df = load_sales()
insights_df = load_table("ai_insights")
page, regions, products, channels, date_window = render_sidebar(sales_df)
filtered_df = apply_filters(sales_df, regions, products, channels, date_window)

if page == "Command Dashboard":
    render_dashboard(filtered_df, insights_df)
else:
    render_report_studio(filtered_df)
