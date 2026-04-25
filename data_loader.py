import pandas as pd


def load_datasets(data_dir="ecommerce_data"):
    """Load all e-commerce CSV datasets and parse date columns."""
    orders = pd.read_csv(
        f"{data_dir}/orders_dataset.csv",
        parse_dates=[
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )
    order_items = pd.read_csv(f"{data_dir}/order_items_dataset.csv")
    products = pd.read_csv(f"{data_dir}/products_dataset.csv")
    customers = pd.read_csv(f"{data_dir}/customers_dataset.csv")
    reviews = pd.read_csv(
        f"{data_dir}/order_reviews_dataset.csv",
        parse_dates=["review_creation_date", "review_answer_timestamp"],
    )
    payments = pd.read_csv(f"{data_dir}/order_payments_dataset.csv")

    return {
        "orders": orders,
        "order_items": order_items,
        "products": products,
        "customers": customers,
        "reviews": reviews,
        "payments": payments,
    }


def prepare_sales_data(orders, order_items):
    """Merge orders with order items for delivered orders and add time columns.

    Returns a DataFrame with one row per order item, filtered to delivered orders only,
    with year and month columns derived from the purchase timestamp.
    """
    sales = pd.merge(
        left=order_items[["order_id", "order_item_id", "product_id", "price"]],
        right=orders[
            [
                "order_id",
                "order_status",
                "order_purchase_timestamp",
                "order_delivered_customer_date",
            ]
        ],
        on="order_id",
    )

    sales_delivered = sales[sales["order_status"] == "delivered"].copy()
    sales_delivered["year"] = sales_delivered["order_purchase_timestamp"].dt.year
    sales_delivered["month"] = sales_delivered["order_purchase_timestamp"].dt.month

    return sales_delivered


def add_delivery_metrics(sales_df, reviews):
    """Add delivery speed (in days) and review scores to the sales DataFrame.

    Returns a deduplicated DataFrame at the order level with delivery_speed,
    review_score, and a categorical delivery_time bucket.
    """
    df = sales_df.copy()
    df["delivery_speed"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.days

    df = df.merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")

    review_speed = df[
        ["order_id", "delivery_speed", "review_score"]
    ].drop_duplicates()

    review_speed = review_speed.copy()
    review_speed["delivery_time"] = pd.cut(
        review_speed["delivery_speed"],
        bins=[0, 3, 7, float("inf")],
        labels=["1-3 days", "4-7 days", "8+ days"],
    )

    return review_speed


def filter_by_period(df, year, month=None):
    """Filter a DataFrame by year, and optionally by month.

    The DataFrame must have 'year' and 'month' columns.
    """
    filtered = df[df["year"] == year]
    if month is not None:
        filtered = filtered[filtered["month"] == month]
    return filtered
