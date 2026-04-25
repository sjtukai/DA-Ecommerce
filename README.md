# E-Commerce Sales Analysis

## Project Structure

```
DA-Ecommerce/
  app.py                  # Streamlit dashboard
  data_loader.py          # Data loading, merging, and filtering
  business_metrics.py     # Business metric calculations
  EDA_Refactored.ipynb    # Jupyter notebook analysis
  ecommerce_data/         # CSV data files
  requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

## Running the Dashboard

```bash
streamlit run app.py
```

The dashboard opens at http://localhost:8501. Use the year selector in the header to
switch the analysis period. The comparison period is automatically set to the prior year.

## Running the Notebook

Open `EDA_Refactored.ipynb` in Jupyter and modify the configuration cell at the top
to set the analysis period:

```python
ANALYSIS_YEAR = 2023
COMPARISON_YEAR = 2022
ANALYSIS_MONTH = None  # Set to 1-12 for a specific month
```

## Modules

### data_loader.py

- `load_datasets(data_dir)` -- load all CSV files with date parsing
- `prepare_sales_data(orders, order_items)` -- merge and filter to delivered orders
- `add_delivery_metrics(sales_df, reviews)` -- compute delivery speed and review data
- `filter_by_period(df, year, month)` -- filter by year and optional month

### business_metrics.py

Revenue, order, category, geographic, and customer experience metric functions.
All functions take DataFrames as input and return computed values or DataFrames.
