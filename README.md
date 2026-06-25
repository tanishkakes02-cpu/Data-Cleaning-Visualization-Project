# 📊 Data Cleaning & Visualization Project

## E-Commerce Sales Data Analysis Pipeline

A complete Python project demonstrating **data preprocessing**, **cleaning**, and **visual storytelling** using an e-commerce sales dataset.

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full pipeline
python main.py
```

---

## 📁 Project Structure

```
task 1/
├── main.py                          # Main entry point
├── requirements.txt                 # Python dependencies
├── README.md                        # Project documentation
├── data/
│   ├── raw/
│   │   └── sales_data_raw.csv       # Original raw dataset (60 records)
│   └── cleaned/
│       └── sales_data_cleaned.csv   # Cleaned & processed dataset
├── src/
│   ├── __init__.py
│   ├── data_cleaning.py             # Data cleaning & preprocessing module
│   └── data_visualization.py        # Visualization & dashboard module
└── reports/
    ├── cleaning_report.txt          # Summary of cleaning operations
    └── visualizations/
        ├── 01_sales_dashboard.png   # Executive KPI Dashboard
        ├── 02_data_quality.png      # Before vs After Comparison
        ├── 03_category_region.png   # Category & Regional Analysis
        ├── 04_customer_payment.png  # Customer & Payment Insights
        ├── 05_correlation_stats.png # Correlation & Statistics
        └── 06_pair_plot.png         # Feature Pair Plot
```

---

## 🔧 Data Cleaning Operations

| Operation | Details |
|-----------|---------|
| **Missing Values** | Ship_Date → median shipping time imputation; Customer_Rating → median imputation |
| **Duplicates** | Exact duplicates + near-duplicates (same customer, product, date, qty) |
| **Outliers** | IQR-based detection & winsorization (capping to bounds) |
| **Negative Values** | Converted negative Total_Amount to absolute values |
| **Recalculation** | Fixed Total_Amount where Qty × Price ≠ Total |
| **Type Corrections** | Dates → datetime, IDs → integer, text trimmed |
| **Feature Engineering** | Added: Order_Month, Order_DayOfWeek, Shipping_Days, Net_Amount |

---

## 📊 Visualizations (Live Demo Gallery)

### 1. Sales Dashboard
KPI cards, revenue by category, regional distribution, monthly trends, and top products.
![Sales Dashboard](reports/visualizations/01_sales_dashboard.png)

### 2. Data Quality Report
Before vs after comparison of missing values, duplicates, and distributions.
![Data Quality Report](reports/visualizations/02_data_quality.png)

### 3. Category & Regional Analysis
Revenue heatmap, average order value, city-wise orders, and rating violin plots.
![Category & Regional Analysis](reports/visualizations/03_category_region.png)

### 4. Customer & Payment Insights
Payment method share, rating distribution, and discount vs revenue.
![Customer & Payment Insights](reports/visualizations/04_customer_payment.png)

### 5. Correlation Analysis
Feature correlation matrix, shipping analysis, and day-of-week patterns.
![Correlation Analysis](reports/visualizations/05_correlation_stats.png)

### 6. Pair Plot
Multi-feature relationship visualization by product category.
![Pair Plot](reports/visualizations/06_pair_plot.png)

---

## 🛠️ Technologies Used

- **Python 3.x**
- **Pandas** — Data manipulation & cleaning
- **NumPy** — Numerical operations
- **Matplotlib** — Chart creation & dashboards
- **Seaborn** — Statistical visualizations

---

## 📌 CLI Options

```bash
python main.py           # Full pipeline (clean + visualize)
python main.py --clean   # Data cleaning only
python main.py --viz     # Visualizations only (requires cleaned data)
```

---

## 📈 Key Learnings

- **Data Preprocessing**: Handling real-world data quality issues
- **Exploratory Data Analysis (EDA)**: Understanding data distributions
- **Visual Storytelling**: Presenting insights through compelling charts
- **Feature Engineering**: Creating derived features for deeper analysis
