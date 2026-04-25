import pandas as pd


def calculate_total_revenue(sales_df):
    """Calculate total revenue from the price column."""
    return sales_df["price"].sum()


def calculate_revenue_growth(current_revenue, previous_revenue):
    """Calculate percentage growth between two revenue figures."""
    return (current_revenue - previous_revenue) / previous_revenue * 100


def calculate_monthly_revenue(sales_df):
    """Calculate total revenue grouped by month.

    Returns a Series indexed by month (1-12) with summed revenue.
    """
    return sales_df.groupby("month")["price"].sum()


def calculate_mom_growth(monthly_revenue):
    """Calculate month-over-month percentage growth from a monthly revenue Series."""
    return monthly_revenue.pct_change() * 100


def calculate_avg_order_value(sales_df):
    """Calculate the average order value (total price per order, then averaged)."""
    return sales_df.groupby("order_id")["price"].sum().mean()


def calculate_total_orders(sales_df):
    """Count the number of unique orders."""
    return sales_df["order_id"].nunique()


def calculate_revenue_by_category(sales_df, products):
    """Calculate total revenue by product category, sorted descending.

    Returns a DataFrame with columns: product_category_name, price.
    """
    merged = pd.merge(
        left=products[["product_id", "product_category_name"]],
        right=sales_df[["product_id", "price"]],
        on="product_id",
    )
    result = (
        merged.groupby("product_category_name")["price"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    return result


def calculate_revenue_by_state(sales_df, orders, customers):
    """Calculate total revenue by customer state, sorted descending.

    Returns a DataFrame with columns: customer_state, price.
    """
    sales_customers = pd.merge(
        left=sales_df[["order_id", "price"]],
        right=orders[["order_id", "customer_id"]],
        on="order_id",
    )
    sales_states = pd.merge(
        left=sales_customers,
        right=customers[["customer_id", "customer_state"]],
        on="customer_id",
    )
    result = (
        sales_states.groupby("customer_state")["price"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    return result


def calculate_avg_review_score(review_speed_df):
    """Calculate the overall average review score."""
    return review_speed_df["review_score"].mean()


def calculate_review_score_distribution(review_speed_df):
    """Calculate the normalized distribution of review scores.

    Returns a Series indexed by review_score with proportions.
    """
    return review_speed_df["review_score"].value_counts(normalize=True).sort_index()


def calculate_delivery_review_correlation(review_speed_df):
    """Calculate average review score by delivery time bucket.

    Returns a DataFrame with columns: delivery_time, review_score.
    """
    return (
        review_speed_df.groupby("delivery_time", observed=False)["review_score"]
        .mean()
        .reset_index()
    )


def calculate_order_status_distribution(orders, year):
    """Calculate the normalized distribution of order statuses for a given year.

    Returns a Series indexed by order_status with proportions.
    """
    orders_year = orders[orders["order_purchase_timestamp"].dt.year == year]
    return orders_year["order_status"].value_counts(normalize=True)


def calculate_avg_delivery_time(review_speed_df):
    """Calculate the average delivery time in days."""
    return review_speed_df["delivery_speed"].mean()
