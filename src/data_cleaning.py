"""
=============================================================================
 DATA CLEANING & PREPROCESSING MODULE
 ─────────────────────────────────────
 This module handles all data quality issues in the raw sales dataset:
   • Missing value detection & imputation
   • Duplicate record identification & removal
   • Outlier detection & handling
   • Data type corrections & validation
   • Negative value fixes
   • Generating a cleaned dataset for analysis
=============================================================================
"""

import pandas as pd
import numpy as np
import os
import warnings

warnings.filterwarnings('ignore')

# ──────────────────────────────────────────────────────────────────────────────
#  CONFIGURATION
# ──────────────────────────────────────────────────────────────────────────────
RAW_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw', 'sales_data_raw.csv')
CLEANED_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'cleaned', 'sales_data_cleaned.csv')
REPORT_PATH = os.path.join(os.path.dirname(__file__), '..', 'reports', 'cleaning_report.txt')


def load_data(filepath):
    """Load the raw CSV dataset."""
    print("=" * 70)
    print("  STEP 1: LOADING RAW DATA")
    print("=" * 70)
    df = pd.read_csv(filepath)
    print(f"  ✅ Loaded {len(df)} rows and {len(df.columns)} columns")
    print(f"  📋 Columns: {list(df.columns)}")
    print(f"  📊 Shape: {df.shape}")
    print()
    return df


def inspect_data(df):
    """Perform initial inspection of the dataset."""
    print("=" * 70)
    print("  STEP 2: DATA INSPECTION")
    print("=" * 70)

    # --- Data Types ---
    print("\n  📌 Data Types:")
    print("  " + "-" * 40)
    for col in df.columns:
        print(f"    {col:25s} → {str(df[col].dtype)}")

    # --- Missing Values ---
    missing = df.isnull().sum()
    missing_pct = (df.isnull().sum() / len(df)) * 100
    print("\n  📌 Missing Values:")
    print("  " + "-" * 40)
    for col in df.columns:
        if missing[col] > 0:
            print(f"    {col:25s} → {missing[col]:3d} missing ({missing_pct[col]:.1f}%)")
    if missing.sum() == 0:
        print("    No missing values found!")
    print(f"\n    Total Missing Values: {missing.sum()}")

    # --- Duplicates ---
    duplicates = df.duplicated().sum()
    print(f"\n  📌 Duplicate Rows: {duplicates}")

    # --- Basic Stats ---
    print("\n  📌 Numerical Summary:")
    print("  " + "-" * 40)
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        print(f"    {col}: min={df[col].min():.2f}, max={df[col].max():.2f}, "
              f"mean={df[col].mean():.2f}, median={df[col].median():.2f}")

    print()
    return missing, duplicates


def handle_duplicates(df):
    """Identify and remove duplicate records."""
    print("=" * 70)
    print("  STEP 3: HANDLING DUPLICATES")
    print("=" * 70)

    # Check for exact duplicates
    exact_dupes = df.duplicated().sum()
    print(f"\n  🔍 Exact duplicate rows found: {exact_dupes}")

    if exact_dupes > 0:
        # Show which rows are duplicates
        dupe_mask = df.duplicated(keep='first')
        dupe_indices = df[dupe_mask].index.tolist()
        print(f"  📍 Duplicate row indices: {dupe_indices}")

        # Remove duplicates, keep first occurrence
        df_clean = df.drop_duplicates(keep='first').reset_index(drop=True)
        print(f"  ✅ Removed {exact_dupes} duplicate rows")
        print(f"  📊 Shape after removal: {df_clean.shape}")
    else:
        df_clean = df.copy()
        print("  ✅ No exact duplicates found")

    # Check for near-duplicates based on key columns
    key_cols = ['Customer_Name', 'Product_Name', 'Order_Date', 'Quantity']
    near_dupes = df_clean.duplicated(subset=key_cols, keep=False)
    if near_dupes.sum() > 0:
        print(f"\n  ⚠️  Near-duplicate entries (same customer, product, date, qty): {near_dupes.sum()}")
        print(df_clean[near_dupes][key_cols].to_string(index=True))
        # Keep only first occurrence
        before = len(df_clean)
        df_clean = df_clean.drop_duplicates(subset=key_cols, keep='first').reset_index(drop=True)
        removed = before - len(df_clean)
        print(f"  ✅ Removed {removed} near-duplicate rows")

    print()
    return df_clean


def handle_missing_values(df):
    """Detect and handle missing values with appropriate strategies."""
    print("=" * 70)
    print("  STEP 4: HANDLING MISSING VALUES")
    print("=" * 70)

    missing_before = df.isnull().sum().sum()
    print(f"\n  📊 Total missing values before: {missing_before}")

    # --- Ship_Date: Fill with estimated date (Order_Date + 4 days) ---
    if 'Ship_Date' in df.columns and df['Ship_Date'].isnull().sum() > 0:
        missing_count = df['Ship_Date'].isnull().sum()
        df['Order_Date'] = pd.to_datetime(df['Order_Date'])
        df['Ship_Date'] = pd.to_datetime(df['Ship_Date'])
        # Calculate median shipping days from existing data
        valid_mask = df['Ship_Date'].notna() & df['Order_Date'].notna()
        median_days = (df.loc[valid_mask, 'Ship_Date'] - df.loc[valid_mask, 'Order_Date']).dt.days.median()
        # Fill missing ship dates
        missing_mask = df['Ship_Date'].isnull()
        df.loc[missing_mask, 'Ship_Date'] = df.loc[missing_mask, 'Order_Date'] + pd.Timedelta(days=int(median_days))
        print(f"\n  🔧 Ship_Date: Filled {missing_count} missing values")
        print(f"     Strategy: Order_Date + {int(median_days)} days (median shipping time)")

    # --- Customer_Rating: Fill with median rating ---
    if 'Customer_Rating' in df.columns and df['Customer_Rating'].isnull().sum() > 0:
        missing_count = df['Customer_Rating'].isnull().sum()
        median_rating = df['Customer_Rating'].median()
        df['Customer_Rating'].fillna(median_rating, inplace=True)
        print(f"\n  🔧 Customer_Rating: Filled {missing_count} missing values")
        print(f"     Strategy: Median imputation (value: {median_rating})")

    missing_after = df.isnull().sum().sum()
    print(f"\n  ✅ Total missing values after: {missing_after}")
    print(f"  📉 Reduced by: {missing_before - missing_after} values")
    print()
    return df


def handle_outliers(df):
    """Detect and handle outliers using IQR method."""
    print("=" * 70)
    print("  STEP 5: HANDLING OUTLIERS")
    print("=" * 70)

    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Amount', 'Customer_Rating',
                    'Discount_Pct', 'Shipping_Cost']
    numeric_cols = [col for col in numeric_cols if col in df.columns]

    total_outliers = 0

    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        # For integer columns, round bounds and ensure non-negative where appropriate
        is_int_col = pd.api.types.is_integer_dtype(df[col])
        if is_int_col:
            lower_bound = max(0, int(np.floor(lower_bound)))
            upper_bound = int(np.ceil(upper_bound))

        outliers = ((df[col] < lower_bound) | (df[col] > upper_bound))
        outlier_count = outliers.sum()

        if outlier_count > 0:
            total_outliers += outlier_count
            print(f"\n  🔍 {col}:")
            print(f"     IQR Range: [{lower_bound}, {upper_bound}]")
            print(f"     Outliers found: {outlier_count}")
            print(f"     Outlier values: {df.loc[outliers, col].values}")

            # Cap outliers (winsorization) instead of removing
            df.loc[df[col] < lower_bound, col] = lower_bound
            df.loc[df[col] > upper_bound, col] = upper_bound
            print(f"     ✅ Capped to bounds [{lower_bound}, {upper_bound}]")

    print(f"\n  📊 Total outliers handled: {total_outliers}")
    print()
    return df


def fix_data_issues(df):
    """Fix specific data quality issues."""
    print("=" * 70)
    print("  STEP 6: FIXING DATA ISSUES")
    print("=" * 70)

    issues_fixed = 0

    # --- Fix negative Total_Amount ---
    if 'Total_Amount' in df.columns:
        negative_mask = df['Total_Amount'] < 0
        neg_count = negative_mask.sum()
        if neg_count > 0:
            print(f"\n  🔧 Negative Total_Amount: {neg_count} records")
            print(f"     Values: {df.loc[negative_mask, 'Total_Amount'].values}")
            df.loc[negative_mask, 'Total_Amount'] = df.loc[negative_mask, 'Total_Amount'].abs()
            print(f"     ✅ Converted to absolute values")
            issues_fixed += neg_count

    # --- Recalculate Total_Amount where it doesn't match Qty × Price ---
    if all(col in df.columns for col in ['Quantity', 'Unit_Price', 'Total_Amount']):
        expected = df['Quantity'] * df['Unit_Price']
        mismatch = (df['Total_Amount'] - expected).abs() > 1.0  # tolerance of 1.0
        mismatch_count = mismatch.sum()
        if mismatch_count > 0:
            print(f"\n  🔧 Total_Amount mismatches (Qty × Price ≠ Total): {mismatch_count} records")
            for idx in df[mismatch].index:
                print(f"     Row {idx}: {df.loc[idx, 'Quantity']} × {df.loc[idx, 'Unit_Price']:.2f} "
                      f"= {expected[idx]:.2f}, but Total = {df.loc[idx, 'Total_Amount']:.2f}")
            df.loc[mismatch, 'Total_Amount'] = expected[mismatch]
            print(f"     ✅ Recalculated {mismatch_count} Total_Amount values")
            issues_fixed += mismatch_count

    # --- Ensure proper data types ---
    print(f"\n  🔧 Converting data types:")
    if 'Order_Date' in df.columns:
        df['Order_Date'] = pd.to_datetime(df['Order_Date'])
        print("     ✅ Order_Date → datetime")
    if 'Ship_Date' in df.columns:
        df['Ship_Date'] = pd.to_datetime(df['Ship_Date'])
        print("     ✅ Ship_Date → datetime")
    if 'Order_ID' in df.columns:
        df['Order_ID'] = df['Order_ID'].astype(int)
        print("     ✅ Order_ID → integer")

    # --- Trim whitespace from string columns ---
    str_cols = df.select_dtypes(include='object').columns
    for col in str_cols:
        df[col] = df[col].str.strip()
    print(f"     ✅ Trimmed whitespace from {len(str_cols)} text columns")

    # --- Add derived features ---
    print(f"\n  🔧 Adding derived features:")
    if 'Order_Date' in df.columns:
        df['Order_Month'] = df['Order_Date'].dt.month_name()
        df['Order_DayOfWeek'] = df['Order_Date'].dt.day_name()
        print("     ✅ Added Order_Month and Order_DayOfWeek")
    if all(col in df.columns for col in ['Ship_Date', 'Order_Date']):
        df['Shipping_Days'] = (df['Ship_Date'] - df['Order_Date']).dt.days
        print("     ✅ Added Shipping_Days")
    if all(col in df.columns for col in ['Total_Amount', 'Discount_Pct']):
        df['Net_Amount'] = df['Total_Amount'] * (1 - df['Discount_Pct'] / 100) + df['Shipping_Cost']
        print("     ✅ Added Net_Amount (after discount + shipping)")

    print(f"\n  📊 Total issues fixed: {issues_fixed}")
    print()
    return df


def generate_cleaning_report(df_raw, df_clean, report_path):
    """Generate a summary report of all cleaning operations."""
    print("=" * 70)
    print("  STEP 7: GENERATING CLEANING REPORT")
    print("=" * 70)

    os.makedirs(os.path.dirname(report_path), exist_ok=True)

    report_lines = [
        "=" * 70,
        "  DATA CLEANING REPORT",
        "  " + "=" * 66,
        "",
        f"  Raw Dataset Shape:      {df_raw.shape[0]} rows × {df_raw.shape[1]} columns",
        f"  Cleaned Dataset Shape:  {df_clean.shape[0]} rows × {df_clean.shape[1]} columns",
        f"  Rows Removed:           {df_raw.shape[0] - df_clean.shape[0]}",
        f"  Columns Added:          {df_clean.shape[1] - df_raw.shape[1]}",
        "",
        "  OPERATIONS PERFORMED:",
        "  " + "-" * 40,
        "  1. Removed exact & near-duplicate records",
        "  2. Imputed missing Ship_Date (median shipping time)",
        "  3. Imputed missing Customer_Rating (median value)",
        "  4. Detected & capped outliers using IQR method",
        "  5. Fixed negative Total_Amount values",
        "  6. Recalculated mismatched Total_Amount (Qty × Price)",
        "  7. Converted data types (dates, integers)",
        "  8. Trimmed whitespace from text columns",
        "  9. Added derived features: Order_Month, Order_DayOfWeek,",
        "     Shipping_Days, Net_Amount",
        "",
        "  FINAL DATA QUALITY:",
        "  " + "-" * 40,
        f"  Missing Values:   {df_clean.isnull().sum().sum()}",
        f"  Duplicate Rows:   {df_clean.duplicated().sum()}",
        f"  Negative Amounts: {(df_clean['Total_Amount'] < 0).sum() if 'Total_Amount' in df_clean.columns else 'N/A'}",
        "",
        "  CLEANED DATASET COLUMNS:",
        "  " + "-" * 40,
    ]

    for col in df_clean.columns:
        report_lines.append(f"    {col:25s} ({df_clean[col].dtype})")

    report_lines.append("")
    report_lines.append("=" * 70)

    report_text = "\n".join(report_lines)

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_text)

    print(f"\n  ✅ Cleaning report saved to: {report_path}")
    print(report_text)
    print()


def save_cleaned_data(df, filepath):
    """Save the cleaned dataset."""
    print("=" * 70)
    print("  STEP 8: SAVING CLEANED DATA")
    print("=" * 70)

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"\n  ✅ Cleaned data saved to: {filepath}")
    print(f"  📊 Final shape: {df.shape}")
    print()


# ──────────────────────────────────────────────────────────────────────────────
#  MAIN EXECUTION
# ──────────────────────────────────────────────────────────────────────────────
def main():
    """Execute the full data cleaning pipeline."""
    print("\n")
    print("╔" + "═" * 68 + "╗")
    print("║" + "  DATA CLEANING & PREPROCESSING PIPELINE".center(68) + "║")
    print("║" + "  ──────────────────────────────────────".center(68) + "║")
    print("║" + "  E-Commerce Sales Dataset".center(68) + "║")
    print("╚" + "═" * 68 + "╝")
    print("\n")

    # Step 1: Load data
    df_raw = load_data(RAW_DATA_PATH)

    # Keep a copy for the report
    df_original = df_raw.copy()

    # Step 2: Inspect data
    inspect_data(df_raw)

    # Step 3: Handle duplicates
    df = handle_duplicates(df_raw)

    # Step 4: Handle missing values
    df = handle_missing_values(df)

    # Step 5: Handle outliers
    df = handle_outliers(df)

    # Step 6: Fix data issues
    df = fix_data_issues(df)

    # Step 7: Generate report
    generate_cleaning_report(df_original, df, REPORT_PATH)

    # Step 8: Save cleaned data
    save_cleaned_data(df, CLEANED_DATA_PATH)

    print("╔" + "═" * 68 + "╗")
    print("║" + "  ✅ DATA CLEANING COMPLETE!".center(68) + "║")
    print("╚" + "═" * 68 + "╝")
    print()

    return df


if __name__ == '__main__':
    cleaned_df = main()
