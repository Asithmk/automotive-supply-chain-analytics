
# Automotive Supply Chain Analytics Dashboard

An interactive portfolio project demonstrating how Python, Pandas, SQL and Streamlit can be used to analyse fictional automotive supply-chain operations.

## 🚀 Live Demo

**[Open the Automotive Supply Chain Analytics Dashboard](https://asithmk-automotive-supply-chain-analytics-app-xrlxvb.streamlit.app/)**

Explore interactive supplier performance analytics, delivery KPIs, inventory monitoring, and business insights.

## Dashboard Preview

![Automotive Supply Chain Analytics Dashboard](screenshots/dashboard.png)

## Project Overview

This project analyses synthetic automotive purchase-order and inventory data to identify supplier delivery performance, monitor inventory levels and generate business insights.

## Key Features

- Generation of 500 synthetic purchase orders
- Supplier and product performance analysis
- On-time delivery and delay KPI calculations
- Monthly order trend analysis
- Inventory valuation and reorder alerts
- Interactive supplier and product filters
- Data quality checks for duplicates, missing values and invalid records
- Business insights and management recommendations
- Downloadable purchase-order data

## Technology Stack

- Python
- Pandas
- SQL
- SQLite
- Streamlit
- Plotly

## Project Structure

```text
automotive-supply-chain-analytics/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── orders.csv
│   └── inventory.csv
└── src/
    ├── data_generator.py
    └── analysis.py
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Asithmk/automotive-supply-chain-analytics.git
cd automotive-supply-chain-analytics
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate the datasets and SQLite database

```bash
python src/data_generator.py
python src/analysis.py
```

### 5. Launch the dashboard

```bash
streamlit run app.py
```

## Data Disclaimer

All data is synthetically generated for educational and portfolio demonstration purposes. This project does not use confidential Mercedes-Benz data or real supplier records.
