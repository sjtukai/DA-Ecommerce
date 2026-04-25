import streamlit as st
import plotly.graph_objects as go

from data_loader import (
    load_datasets,
    prepare_sales_data,
    add_delivery_metrics,
    filter_by_period,
)
from business_metrics import (
    calculate_total_revenue,
    calculate_revenue_growth,
    calculate_monthly_revenue,
    calculate_mom_growth,
    calculate_avg_order_value,
    calculate_total_orders,
    calculate_revenue_by_category,
    calculate_revenue_by_state,
    calculate_avg_review_score,
    calculate_delivery_review_correlation,
    calculate_avg_delivery_time,
)

st.set_page_config(page_title="E-Commerce Dashboard", layout="wide")

BLUE_SCALE = [
    "#D4E9F2", "#B5D9E8", "#89C4DE", "#5BA4C9", "#2C6E91",
    "#1E5A7A", "#154963", "#0E394F", "#092B3D", "#051E2C",
]

CARD_CSS = """
<style>
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 20px 16px;
        text-align: center;
    }
    .kpi-card .label {
        font-size: 14px;
        color: #666666;
        margin-bottom: 4px;
    }
    .kpi-card .value {
        font-size: 28px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 4px;
    }
    .kpi-card .trend-up {
        font-size: 14px;
        color: #16a34a;
        font-weight: 600;
    }
    .kpi-card .trend-down {
        font-size: 14px;
        color: #dc2626;
        font-weight: 600;
    }
    .bottom-card {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 28px 16px;
        text-align: center;
        min-height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .bottom-card .value {
        font-size: 32px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 4px;
    }
    .bottom-card .label {
        font-size: 14px;
        color: #666666;
    }
    .bottom-card .trend-up {
        font-size: 14px;
        color: #16a34a;
        font-weight: 600;
    }
    .bottom-card .trend-down {
        font-size: 14px;
        color: #dc2626;
        font-weight: 600;
    }
    .stars {
        font-size: 22px;
        color: #f59e0b;
        letter-spacing: 2px;
    }
</style>
"""

st.markdown(CARD_CSS, unsafe_allow_html=True)


def format_compact(value):
    """Format a number as $1.2M or $300K."""
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:.0f}K"
    return f"${value:,.0f}"


def render_trend(value, suffix="%"):
    """Return HTML for a trend indicator with arrow and color."""
    if value >= 0:
        arrow = "&#9650;"
        css_class = "trend-up"
    else:
        arrow = "&#9660;"
        css_class = "trend-down"
    return f'<div class="{css_class}">{arrow} {value:+.2f}{suffix}</div>'


def render_kpi_card(label, value, trend_html=""):
    """Render a KPI card with label, value, and optional trend indicator."""
    st.markdown(
        f'<div class="kpi-card">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{value}</div>'
        f'{trend_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_stars(score):
    """Return star characters for a review score (filled + empty out of 5)."""
    full = int(round(score))
    return ("*" * full) + ("*" * (5 - full)).replace("*", "")


def build_revenue_trend_chart(monthly_current, monthly_comparison, period, comparison):
    """Build a Plotly line chart comparing two periods' monthly revenue."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly_comparison.index,
        y=monthly_comparison.values,
        mode="lines+markers",
        name=comparison,
        line=dict(color="#B5D9E8", width=2, dash="dash"),
        marker=dict(size=5),
    ))
    fig.add_trace(go.Scatter(
        x=monthly_current.index,
        y=monthly_current.values,
        mode="lines+markers",
        name=period,
        line=dict(color="#2C6E91", width=3),
        marker=dict(size=6),
    ))
    fig.update_layout(
        title=dict(text=f"Monthly Revenue Trend", font=dict(size=16)),
        xaxis=dict(
            title="Month",
            tickmode="linear",
            dtick=1,
            gridcolor="#f0f0f0",
        ),
        yaxis=dict(
            title="Revenue (USD)",
            tickformat="$~s",
            gridcolor="#f0f0f0",
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="white",
        margin=dict(l=40, r=20, t=60, b=40),
        height=380,
    )
    return fig


def build_category_chart(category_revenue):
    """Build a horizontal bar chart for top 10 categories with blue gradient."""
    top10 = category_revenue.head(10).iloc[::-1]
    max_val = top10["price"].max()
    min_val = top10["price"].min()

    if max_val == min_val:
        colors = ["#2C6E91"] * len(top10)
    else:
        colors = []
        for val in top10["price"]:
            ratio = (val - min_val) / (max_val - min_val)
            idx = int(ratio * (len(BLUE_SCALE) - 1))
            colors.append(BLUE_SCALE[idx])

    labels = [format_compact(v) for v in top10["price"]]

    fig = go.Figure(go.Bar(
        x=top10["price"],
        y=top10["product_category_name"],
        orientation="h",
        marker_color=colors,
        text=labels,
        textposition="outside",
        textfont=dict(size=11),
    ))
    fig.update_layout(
        title=dict(text="Top 10 Product Categories by Revenue", font=dict(size=16)),
        xaxis=dict(title="Revenue (USD)", tickformat="$~s", gridcolor="#f0f0f0"),
        yaxis=dict(title=""),
        plot_bgcolor="white",
        margin=dict(l=40, r=80, t=60, b=40),
        height=380,
    )
    return fig


def build_state_map(state_revenue):
    """Build a US choropleth map colored by revenue."""
    fig = go.Figure(go.Choropleth(
        locations=state_revenue["customer_state"],
        z=state_revenue["price"],
        locationmode="USA-states",
        colorscale="Blues",
        colorbar=dict(title="Revenue (USD)", tickformat="$~s"),
    ))
    fig.update_layout(
        title=dict(text="Revenue by State", font=dict(size=16)),
        geo=dict(scope="usa", bgcolor="white"),
        margin=dict(l=0, r=0, t=60, b=0),
        height=380,
    )
    return fig


def build_delivery_satisfaction_chart(delivery_review):
    """Build a bar chart of average review score by delivery time bucket."""
    fig = go.Figure(go.Bar(
        x=delivery_review["delivery_time"].astype(str),
        y=delivery_review["review_score"],
        marker_color="#2C6E91",
        text=[f"{v:.2f}" for v in delivery_review["review_score"]],
        textposition="outside",
        textfont=dict(size=12),
    ))
    fig.update_layout(
        title=dict(text="Customer Satisfaction vs Delivery Time", font=dict(size=16)),
        xaxis=dict(title="Delivery Time"),
        yaxis=dict(
            title="Average Review Score",
            range=[0, 5.5],
            gridcolor="#f0f0f0",
        ),
        plot_bgcolor="white",
        margin=dict(l=40, r=20, t=60, b=40),
        height=380,
    )
    return fig


@st.cache_data
def load_all_data():
    data = load_datasets("ecommerce_data")
    sales_delivered = prepare_sales_data(data["orders"], data["order_items"])
    available_years = sorted(sales_delivered["year"].unique())
    return data, sales_delivered, available_years


data, sales_delivered, available_years = load_all_data()
orders = data["orders"]
products = data["products"]
customers = data["customers"]
reviews = data["reviews"]

# --- Header ---
header_left, header_right = st.columns([3, 1])
with header_left:
    st.markdown("## E-Commerce Sales Dashboard")
with header_right:
    analysis_year = st.selectbox("Analysis Year", available_years, index=available_years.index(2023) if 2023 in available_years else len(available_years) - 1)

comparison_year = analysis_year - 1
period_label = str(analysis_year)
comparison_label = str(comparison_year)

sales_current = filter_by_period(sales_delivered, analysis_year)
sales_prev = filter_by_period(sales_delivered, comparison_year)

if sales_current.empty:
    st.warning(f"No delivered order data for {analysis_year}.")
    st.stop()

# --- Compute metrics ---
revenue_current = calculate_total_revenue(sales_current)
revenue_prev = calculate_total_revenue(sales_prev) if not sales_prev.empty else 0
revenue_growth = calculate_revenue_growth(revenue_current, revenue_prev) if revenue_prev else 0

monthly_current = calculate_monthly_revenue(sales_current)
mom = calculate_mom_growth(monthly_current)
avg_mom = mom.mean()

aov_current = calculate_avg_order_value(sales_current)
aov_prev = calculate_avg_order_value(sales_prev) if not sales_prev.empty else 0
aov_growth = calculate_revenue_growth(aov_current, aov_prev) if aov_prev else 0

orders_current = calculate_total_orders(sales_current)
orders_prev = calculate_total_orders(sales_prev) if not sales_prev.empty else 0
orders_growth = calculate_revenue_growth(orders_current, orders_prev) if orders_prev else 0

monthly_prev = calculate_monthly_revenue(sales_prev) if not sales_prev.empty else None

category_revenue = calculate_revenue_by_category(sales_current, products)
state_revenue = calculate_revenue_by_state(sales_current, orders, customers)

review_speed = add_delivery_metrics(sales_current, reviews)
avg_review = calculate_avg_review_score(review_speed)
avg_delivery_current = calculate_avg_delivery_time(review_speed)
delivery_review = calculate_delivery_review_correlation(review_speed)

if not sales_prev.empty:
    review_speed_prev = add_delivery_metrics(sales_prev, reviews)
    avg_delivery_prev = calculate_avg_delivery_time(review_speed_prev)
    delivery_trend = avg_delivery_current - avg_delivery_prev
else:
    delivery_trend = 0

# --- KPI Row ---
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    render_kpi_card(
        "Total Revenue",
        format_compact(revenue_current),
        render_trend(revenue_growth) if revenue_prev else "",
    )
with kpi2:
    render_kpi_card(
        "Avg Monthly Growth",
        f"{avg_mom:+.2f}%",
    )
with kpi3:
    render_kpi_card(
        "Average Order Value",
        f"${aov_current:,.2f}",
        render_trend(aov_growth) if aov_prev else "",
    )
with kpi4:
    render_kpi_card(
        "Total Orders",
        f"{orders_current:,}",
        render_trend(orders_growth) if orders_prev else "",
    )

st.markdown("<br>", unsafe_allow_html=True)

# --- Charts Grid 2x2 ---
chart_top_left, chart_top_right = st.columns(2)
with chart_top_left:
    st.plotly_chart(
        build_revenue_trend_chart(monthly_current, monthly_prev, period_label, comparison_label),
        use_container_width=True,
    )
with chart_top_right:
    st.plotly_chart(
        build_category_chart(category_revenue),
        use_container_width=True,
    )

chart_bot_left, chart_bot_right = st.columns(2)
with chart_bot_left:
    st.plotly_chart(
        build_state_map(state_revenue),
        use_container_width=True,
    )
with chart_bot_right:
    st.plotly_chart(
        build_delivery_satisfaction_chart(delivery_review),
        use_container_width=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# --- Bottom Row ---
bot_left, bot_right = st.columns(2)

with bot_left:
    delivery_trend_html = render_trend(delivery_trend, suffix=" days")
    # For delivery, lower is better: flip the color
    if delivery_trend < 0:
        delivery_trend_html = delivery_trend_html.replace("trend-down", "trend-up")
    elif delivery_trend > 0:
        delivery_trend_html = delivery_trend_html.replace("trend-up", "trend-down")

    st.markdown(
        f'<div class="bottom-card">'
        f'<div class="label">Average Delivery Time</div>'
        f'<div class="value">{avg_delivery_current:.1f} days</div>'
        f'{delivery_trend_html}'
        f'</div>',
        unsafe_allow_html=True,
    )

with bot_right:
    full_stars = int(round(avg_review))
    empty_stars = 5 - full_stars
    stars_html = ("&#9733;" * full_stars) + ("&#9734;" * empty_stars)

    st.markdown(
        f'<div class="bottom-card">'
        f'<div class="value">{avg_review:.2f}</div>'
        f'<div class="stars">{stars_html}</div>'
        f'<div class="label">Average Review Score</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
