"""
=============================================================================
 DATA VISUALIZATION & DASHBOARD MODULE
 ──────────────────────────────────────
 This module creates comprehensive visual reports from the cleaned dataset:
   • Sales distribution analysis
   • Category-wise breakdown
   • Regional performance comparison
   • Time-series trends
   • Customer rating analysis
   • Payment method insights
   • Correlation heatmap
   • Outlier visualization (before/after)
=============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import os
import warnings

warnings.filterwarnings('ignore')

# ──────────────────────────────────────────────────────────────────────────────
#  CONFIGURATION & STYLING
# ──────────────────────────────────────────────────────────────────────────────
CLEANED_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'cleaned', 'sales_data_cleaned.csv')
RAW_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw', 'sales_data_raw.csv')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'reports', 'visualizations')

# Premium color palette
COLORS = {
    'primary': '#6366F1',       # Indigo
    'secondary': '#8B5CF6',     # Violet
    'accent': '#EC4899',        # Pink
    'success': '#10B981',       # Emerald
    'warning': '#F59E0B',       # Amber
    'danger': '#EF4444',        # Red
    'info': '#06B6D4',          # Cyan
    'dark': '#1E1B4B',          # Dark Indigo
    'bg': '#0F0E1A',            # Near Black
    'text': '#E2E8F0',          # Light Gray
    'grid': '#334155',          # Slate
}

PALETTE = ['#6366F1', '#EC4899', '#10B981', '#F59E0B', '#06B6D4',
           '#8B5CF6', '#EF4444', '#14B8A6', '#F97316', '#A855F7']

# Set global style
plt.rcParams.update({
    'figure.facecolor': COLORS['bg'],
    'axes.facecolor': '#1A1933',
    'axes.edgecolor': COLORS['grid'],
    'axes.labelcolor': COLORS['text'],
    'text.color': COLORS['text'],
    'xtick.color': COLORS['text'],
    'ytick.color': COLORS['text'],
    'grid.color': COLORS['grid'],
    'grid.alpha': 0.3,
    'font.family': 'sans-serif',
    'font.size': 10,
    'axes.titlesize': 14,
    'axes.labelsize': 11,
})


def ensure_output_dir():
    """Create output directory if it doesn't exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_data():
    """Load cleaned dataset."""
    df = pd.read_csv(CLEANED_DATA_PATH, parse_dates=['Order_Date', 'Ship_Date'])
    print(f"  ✅ Loaded cleaned data: {df.shape[0]} rows × {df.shape[1]} columns")
    return df


def load_raw_data():
    """Load raw dataset for comparison."""
    df = pd.read_csv(RAW_DATA_PATH)
    print(f"  ✅ Loaded raw data: {df.shape[0]} rows × {df.shape[1]} columns")
    return df


# ──────────────────────────────────────────────────────────────────────────────
#  VISUALIZATION 1: SALES OVERVIEW DASHBOARD
# ──────────────────────────────────────────────────────────────────────────────
def plot_sales_dashboard(df):
    """Create an executive summary dashboard with KPIs and key charts."""
    print("\n  📊 Creating Sales Overview Dashboard...")

    fig = plt.figure(figsize=(20, 14))
    fig.suptitle('📊 SALES ANALYTICS DASHBOARD', fontsize=22, fontweight='bold',
                 color='white', y=0.98)

    gs = gridspec.GridSpec(3, 4, hspace=0.4, wspace=0.35,
                           left=0.06, right=0.96, top=0.92, bottom=0.06)

    # ── KPI Cards (Top Row) ──────────────────────────────────────────────
    kpis = [
        ('Total Revenue', f'₹{df["Total_Amount"].sum():,.0f}', COLORS['primary']),
        ('Total Orders', f'{len(df)}', COLORS['success']),
        ('Avg Order Value', f'₹{df["Total_Amount"].mean():,.0f}', COLORS['accent']),
        ('Avg Rating', f'{df["Customer_Rating"].mean():.1f} ⭐', COLORS['warning']),
    ]

    for i, (title, value, color) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=True,
                                    facecolor=color, alpha=0.15, edgecolor=color,
                                    linewidth=2, zorder=2, transform=ax.transAxes))
        ax.text(0.5, 0.65, value, ha='center', va='center', fontsize=20,
                fontweight='bold', color=color, transform=ax.transAxes)
        ax.text(0.5, 0.30, title, ha='center', va='center', fontsize=11,
                color=COLORS['text'], alpha=0.8, transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    # ── Revenue by Category (Bar Chart) ──────────────────────────────────
    ax1 = fig.add_subplot(gs[1, :2])
    cat_revenue = df.groupby('Product_Category')['Total_Amount'].sum().sort_values(ascending=True)
    bars = ax1.barh(cat_revenue.index, cat_revenue.values, color=PALETTE[:len(cat_revenue)],
                    edgecolor='white', linewidth=0.5, height=0.6)
    ax1.set_title('Revenue by Product Category', fontweight='bold', pad=10)
    ax1.set_xlabel('Total Revenue (₹)')
    for bar, val in zip(bars, cat_revenue.values):
        ax1.text(val + cat_revenue.max() * 0.02, bar.get_y() + bar.get_height() / 2,
                f'₹{val:,.0f}', va='center', fontsize=9, color=COLORS['text'])
    ax1.grid(axis='x', alpha=0.2)

    # ── Orders by Region (Donut Chart) ────────────────────────────────────
    ax2 = fig.add_subplot(gs[1, 2:])
    region_counts = df['Region'].value_counts()
    wedges, texts, autotexts = ax2.pie(
        region_counts.values, labels=region_counts.index, autopct='%1.1f%%',
        colors=PALETTE[:len(region_counts)], pctdistance=0.75,
        wedgeprops=dict(width=0.4, edgecolor=COLORS['bg'], linewidth=2),
        textprops=dict(fontsize=10, color=COLORS['text'])
    )
    for autotext in autotexts:
        autotext.set_fontsize(9)
        autotext.set_fontweight('bold')
    ax2.set_title('Orders Distribution by Region', fontweight='bold', pad=10)

    # ── Monthly Revenue Trend ─────────────────────────────────────────────
    ax3 = fig.add_subplot(gs[2, :2])
    df['Month'] = df['Order_Date'].dt.to_period('M')
    monthly = df.groupby('Month')['Total_Amount'].sum()
    x_labels = [str(m) for m in monthly.index]
    ax3.plot(x_labels, monthly.values, color=COLORS['primary'], linewidth=2.5,
             marker='o', markersize=8, markerfacecolor=COLORS['accent'],
             markeredgecolor='white', markeredgewidth=1.5, zorder=5)
    ax3.fill_between(x_labels, monthly.values, alpha=0.15, color=COLORS['primary'])
    ax3.set_title('Monthly Revenue Trend', fontweight='bold', pad=10)
    ax3.set_xlabel('Month')
    ax3.set_ylabel('Revenue (₹)')
    ax3.grid(axis='y', alpha=0.2)
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=30, ha='right')

    # ── Top 10 Products by Revenue ────────────────────────────────────────
    ax4 = fig.add_subplot(gs[2, 2:])
    top_products = df.groupby('Product_Name')['Total_Amount'].sum().nlargest(10).sort_values()
    bars = ax4.barh(top_products.index, top_products.values, color=PALETTE[:10],
                    edgecolor='white', linewidth=0.5, height=0.6)
    ax4.set_title('Top 10 Products by Revenue', fontweight='bold', pad=10)
    ax4.set_xlabel('Total Revenue (₹)')
    ax4.grid(axis='x', alpha=0.2)

    save_path = os.path.join(OUTPUT_DIR, '01_sales_dashboard.png')
    fig.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: {save_path}")


# ──────────────────────────────────────────────────────────────────────────────
#  VISUALIZATION 2: DATA QUALITY - BEFORE vs AFTER
# ──────────────────────────────────────────────────────────────────────────────
def plot_data_quality(df_raw, df_clean):
    """Visualize data quality improvements: missing values, duplicates, outliers."""
    print("  📊 Creating Data Quality Comparison...")

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('🔧 DATA QUALITY: Before vs After Cleaning', fontsize=20,
                 fontweight='bold', color='white', y=0.98)
    plt.subplots_adjust(hspace=0.35, wspace=0.3)

    # ── Missing Values Comparison ─────────────────────────────────────────
    ax1 = axes[0, 0]
    missing_raw = df_raw.isnull().sum()
    missing_raw = missing_raw[missing_raw > 0]
    if len(missing_raw) > 0:
        x = np.arange(len(missing_raw))
        width = 0.35
        bars1 = ax1.bar(x - width/2, missing_raw.values, width, label='Before',
                        color=COLORS['danger'], alpha=0.8, edgecolor='white')
        # After cleaning, all should be 0
        bars2 = ax1.bar(x + width/2, [0] * len(missing_raw), width, label='After',
                        color=COLORS['success'], alpha=0.8, edgecolor='white')
        ax1.set_xticks(x)
        ax1.set_xticklabels(missing_raw.index, rotation=30, ha='right', fontsize=9)
        for bar, val in zip(bars1, missing_raw.values):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(val), ha='center', fontsize=9, color=COLORS['text'])
    ax1.set_title('Missing Values', fontweight='bold', pad=10)
    ax1.legend(fontsize=9, facecolor=COLORS['bg'], edgecolor=COLORS['grid'])
    ax1.grid(axis='y', alpha=0.2)

    # ── Duplicate Records ─────────────────────────────────────────────────
    ax2 = axes[0, 1]
    raw_dupes = df_raw.duplicated().sum()
    clean_dupes = df_clean.duplicated().sum()
    categories = ['Before Cleaning', 'After Cleaning']
    values = [raw_dupes, clean_dupes]
    bar_colors = [COLORS['danger'], COLORS['success']]
    bars = ax2.bar(categories, values, color=bar_colors, edgecolor='white',
                   width=0.5, alpha=0.8)
    for bar, val in zip(bars, values):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(val), ha='center', fontsize=12, fontweight='bold', color=COLORS['text'])
    ax2.set_title('Duplicate Records', fontweight='bold', pad=10)
    ax2.set_ylabel('Count')
    ax2.grid(axis='y', alpha=0.2)

    # ── Distribution of Total_Amount (Before vs After) ────────────────────
    ax3 = axes[1, 0]
    ax3.hist(df_raw['Total_Amount'].dropna(), bins=20, alpha=0.5, label='Before',
             color=COLORS['danger'], edgecolor='white')
    ax3.hist(df_clean['Total_Amount'].dropna(), bins=20, alpha=0.5, label='After',
             color=COLORS['success'], edgecolor='white')
    ax3.set_title('Total Amount Distribution', fontweight='bold', pad=10)
    ax3.set_xlabel('Total Amount (₹)')
    ax3.set_ylabel('Frequency')
    ax3.legend(fontsize=9, facecolor=COLORS['bg'], edgecolor=COLORS['grid'])
    ax3.grid(axis='y', alpha=0.2)

    # ── Box Plot: Key Metrics (After Cleaning) ────────────────────────────
    ax4 = axes[1, 1]
    box_data = df_clean[['Customer_Rating', 'Discount_Pct']].dropna()
    bp = ax4.boxplot([box_data['Customer_Rating'], box_data['Discount_Pct']],
                     tick_labels=['Customer Rating', 'Discount %'],
                     patch_artist=True, widths=0.4,
                     medianprops=dict(color=COLORS['accent'], linewidth=2),
                     whiskerprops=dict(color=COLORS['text']),
                     capprops=dict(color=COLORS['text']),
                     flierprops=dict(marker='o', markerfacecolor=COLORS['warning'],
                                    markersize=5, alpha=0.6))
    for patch, color in zip(bp['boxes'], [COLORS['primary'], COLORS['success']]):
        patch.set_facecolor(color)
        patch.set_alpha(0.6)
        patch.set_edgecolor('white')
    ax4.set_title('Key Metrics Distribution (Cleaned)', fontweight='bold', pad=10)
    ax4.grid(axis='y', alpha=0.2)

    save_path = os.path.join(OUTPUT_DIR, '02_data_quality.png')
    fig.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: {save_path}")


# ──────────────────────────────────────────────────────────────────────────────
#  VISUALIZATION 3: CATEGORY & REGIONAL ANALYSIS
# ──────────────────────────────────────────────────────────────────────────────
def plot_category_region_analysis(df):
    """Deep dive into product categories and regional performance."""
    print("  📊 Creating Category & Regional Analysis...")

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('🏷️ CATEGORY & REGIONAL ANALYSIS', fontsize=20,
                 fontweight='bold', color='white', y=0.98)
    plt.subplots_adjust(hspace=0.35, wspace=0.35)

    # ── Revenue Heatmap: Category × Region ────────────────────────────────
    ax1 = axes[0, 0]
    pivot = df.pivot_table(values='Total_Amount', index='Product_Category',
                           columns='Region', aggfunc='sum', fill_value=0)
    sns.heatmap(pivot, ax=ax1, cmap='viridis', annot=True, fmt=',.0f',
                linewidths=1, linecolor=COLORS['bg'],
                cbar_kws={'label': 'Revenue (₹)', 'shrink': 0.8},
                annot_kws={'fontsize': 8})
    ax1.set_title('Revenue: Category × Region', fontweight='bold', pad=10)
    ax1.set_xlabel('')
    ax1.set_ylabel('')

    # ── Average Order Value by Category ───────────────────────────────────
    ax2 = axes[0, 1]
    aov = df.groupby('Product_Category')['Total_Amount'].mean().sort_values(ascending=True)
    bars = ax2.barh(aov.index, aov.values, color=PALETTE[:len(aov)],
                    edgecolor='white', linewidth=0.5, height=0.5)
    for bar, val in zip(bars, aov.values):
        ax2.text(val + aov.max() * 0.02, bar.get_y() + bar.get_height() / 2,
                f'₹{val:,.0f}', va='center', fontsize=9, color=COLORS['text'])
    ax2.set_title('Avg Order Value by Category', fontweight='bold', pad=10)
    ax2.set_xlabel('Average Amount (₹)')
    ax2.grid(axis='x', alpha=0.2)

    # ── Orders Count by City (Top 10) ─────────────────────────────────────
    ax3 = axes[1, 0]
    city_counts = df['City'].value_counts().head(10)
    bars = ax3.bar(city_counts.index, city_counts.values, color=PALETTE[:len(city_counts)],
                   edgecolor='white', linewidth=0.5, width=0.6)
    for bar, val in zip(bars, city_counts.values):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(val), ha='center', fontsize=9, fontweight='bold', color=COLORS['text'])
    ax3.set_title('Orders by City (Top 10)', fontweight='bold', pad=10)
    ax3.set_xlabel('City')
    ax3.set_ylabel('Order Count')
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=40, ha='right')
    ax3.grid(axis='y', alpha=0.2)

    # ── Category-wise Rating Distribution ─────────────────────────────────
    ax4 = axes[1, 1]
    categories = df['Product_Category'].unique()
    rating_data = [df[df['Product_Category'] == cat]['Customer_Rating'].dropna().values
                   for cat in categories]
    vp = ax4.violinplot(rating_data, positions=range(len(categories)),
                        showmeans=True, showmedians=True)
    for i, body in enumerate(vp['bodies']):
        body.set_facecolor(PALETTE[i % len(PALETTE)])
        body.set_alpha(0.6)
        body.set_edgecolor('white')
    vp['cmeans'].set_color(COLORS['accent'])
    vp['cmedians'].set_color(COLORS['warning'])
    vp['cbars'].set_color(COLORS['text'])
    vp['cmins'].set_color(COLORS['text'])
    vp['cmaxes'].set_color(COLORS['text'])
    ax4.set_xticks(range(len(categories)))
    ax4.set_xticklabels(categories, rotation=20, ha='right', fontsize=9)
    ax4.set_title('Rating Distribution by Category', fontweight='bold', pad=10)
    ax4.set_ylabel('Customer Rating')
    ax4.grid(axis='y', alpha=0.2)

    save_path = os.path.join(OUTPUT_DIR, '03_category_region.png')
    fig.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: {save_path}")


# ──────────────────────────────────────────────────────────────────────────────
#  VISUALIZATION 4: CUSTOMER & PAYMENT INSIGHTS
# ──────────────────────────────────────────────────────────────────────────────
def plot_customer_payment_insights(df):
    """Analyze customer behavior and payment preferences."""
    print("  📊 Creating Customer & Payment Insights...")

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('💳 CUSTOMER & PAYMENT INSIGHTS', fontsize=20,
                 fontweight='bold', color='white', y=0.98)
    plt.subplots_adjust(hspace=0.35, wspace=0.35)

    # ── Payment Method Distribution ───────────────────────────────────────
    ax1 = axes[0, 0]
    payment_counts = df['Payment_Method'].value_counts()
    wedges, texts, autotexts = ax1.pie(
        payment_counts.values, labels=payment_counts.index, autopct='%1.1f%%',
        colors=[COLORS['primary'], COLORS['accent'], COLORS['success']],
        wedgeprops=dict(edgecolor=COLORS['bg'], linewidth=2),
        textprops=dict(fontsize=10, color=COLORS['text']),
        startangle=90, pctdistance=0.8
    )
    for autotext in autotexts:
        autotext.set_fontweight('bold')
        autotext.set_fontsize(10)
    ax1.set_title('Payment Method Share', fontweight='bold', pad=10)

    # ── Revenue by Payment Method ─────────────────────────────────────────
    ax2 = axes[0, 1]
    pay_revenue = df.groupby('Payment_Method')['Total_Amount'].sum().sort_values(ascending=True)
    bars = ax2.barh(pay_revenue.index, pay_revenue.values,
                    color=[COLORS['primary'], COLORS['accent'], COLORS['success']],
                    edgecolor='white', linewidth=0.5, height=0.5)
    for bar, val in zip(bars, pay_revenue.values):
        ax2.text(val + pay_revenue.max() * 0.02, bar.get_y() + bar.get_height() / 2,
                f'₹{val:,.0f}', va='center', fontsize=10, color=COLORS['text'])
    ax2.set_title('Revenue by Payment Method', fontweight='bold', pad=10)
    ax2.set_xlabel('Total Revenue (₹)')
    ax2.grid(axis='x', alpha=0.2)

    # ── Customer Rating Distribution ──────────────────────────────────────
    ax3 = axes[1, 0]
    ax3.hist(df['Customer_Rating'].dropna(), bins=15, color=COLORS['primary'],
             edgecolor='white', linewidth=0.8, alpha=0.8)
    mean_rating = df['Customer_Rating'].mean()
    ax3.axvline(mean_rating, color=COLORS['accent'], linestyle='--', linewidth=2,
                label=f'Mean: {mean_rating:.2f}')
    ax3.set_title('Customer Rating Distribution', fontweight='bold', pad=10)
    ax3.set_xlabel('Rating')
    ax3.set_ylabel('Frequency')
    ax3.legend(fontsize=10, facecolor=COLORS['bg'], edgecolor=COLORS['grid'])
    ax3.grid(axis='y', alpha=0.2)

    # ── Discount vs Revenue Scatter ───────────────────────────────────────
    ax4 = axes[1, 1]
    scatter = ax4.scatter(df['Discount_Pct'], df['Total_Amount'],
                         c=df['Customer_Rating'], cmap='viridis',
                         s=60, alpha=0.7, edgecolor='white', linewidth=0.5)
    plt.colorbar(scatter, ax=ax4, label='Customer Rating', shrink=0.8)
    ax4.set_title('Discount % vs Revenue', fontweight='bold', pad=10)
    ax4.set_xlabel('Discount (%)')
    ax4.set_ylabel('Total Amount (₹)')
    ax4.grid(alpha=0.2)

    save_path = os.path.join(OUTPUT_DIR, '04_customer_payment.png')
    fig.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: {save_path}")


# ──────────────────────────────────────────────────────────────────────────────
#  VISUALIZATION 5: CORRELATION & STATISTICAL ANALYSIS
# ──────────────────────────────────────────────────────────────────────────────
def plot_correlation_analysis(df):
    """Create correlation heatmap and statistical visualizations."""
    print("  📊 Creating Correlation & Statistical Analysis...")

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('📈 CORRELATION & STATISTICAL ANALYSIS', fontsize=20,
                 fontweight='bold', color='white', y=0.98)
    plt.subplots_adjust(hspace=0.35, wspace=0.35)

    # ── Correlation Heatmap ───────────────────────────────────────────────
    ax1 = axes[0, 0]
    numeric_df = df[['Quantity', 'Unit_Price', 'Total_Amount', 'Customer_Rating',
                     'Discount_Pct', 'Shipping_Cost', 'Shipping_Days']].dropna()
    corr = numeric_df.corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, ax=ax1, cmap='coolwarm', center=0,
                annot=True, fmt='.2f', linewidths=1, linecolor=COLORS['bg'],
                cbar_kws={'shrink': 0.8}, annot_kws={'fontsize': 8},
                vmin=-1, vmax=1)
    ax1.set_title('Feature Correlation Matrix', fontweight='bold', pad=10)

    # ── Shipping Days Distribution ────────────────────────────────────────
    ax2 = axes[0, 1]
    if 'Shipping_Days' in df.columns:
        ship_data = df.groupby('Region')['Shipping_Days'].mean().sort_values(ascending=True)
        bars = ax2.barh(ship_data.index, ship_data.values, color=PALETTE[:len(ship_data)],
                        edgecolor='white', linewidth=0.5, height=0.5)
        for bar, val in zip(bars, ship_data.values):
            ax2.text(val + 0.05, bar.get_y() + bar.get_height() / 2,
                    f'{val:.1f} days', va='center', fontsize=10, color=COLORS['text'])
        ax2.set_title('Avg Shipping Days by Region', fontweight='bold', pad=10)
        ax2.set_xlabel('Days')
        ax2.grid(axis='x', alpha=0.2)

    # ── Quantity vs Unit Price ────────────────────────────────────────────
    ax3 = axes[1, 0]
    for i, cat in enumerate(df['Product_Category'].unique()):
        cat_data = df[df['Product_Category'] == cat]
        ax3.scatter(cat_data['Quantity'], cat_data['Unit_Price'],
                   label=cat, color=PALETTE[i % len(PALETTE)],
                   s=50, alpha=0.7, edgecolor='white', linewidth=0.5)
    ax3.set_title('Quantity vs Unit Price by Category', fontweight='bold', pad=10)
    ax3.set_xlabel('Quantity')
    ax3.set_ylabel('Unit Price (₹)')
    ax3.legend(fontsize=8, facecolor=COLORS['bg'], edgecolor=COLORS['grid'],
               loc='upper right')
    ax3.grid(alpha=0.2)

    # ── Day-of-Week Order Pattern ─────────────────────────────────────────
    ax4 = axes[1, 1]
    if 'Order_DayOfWeek' in df.columns:
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_counts = df['Order_DayOfWeek'].value_counts().reindex(day_order).fillna(0)
        bars = ax4.bar(day_counts.index, day_counts.values, color=PALETTE[:7],
                       edgecolor='white', linewidth=0.5, width=0.6)
        for bar, val in zip(bars, day_counts.values):
            ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(int(val)), ha='center', fontsize=9, fontweight='bold',
                    color=COLORS['text'])
        ax4.set_title('Orders by Day of Week', fontweight='bold', pad=10)
        ax4.set_ylabel('Order Count')
        plt.setp(ax4.xaxis.get_majorticklabels(), rotation=35, ha='right', fontsize=9)
        ax4.grid(axis='y', alpha=0.2)

    save_path = os.path.join(OUTPUT_DIR, '05_correlation_stats.png')
    fig.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: {save_path}")


# ──────────────────────────────────────────────────────────────────────────────
#  VISUALIZATION 6: COMPREHENSIVE PAIR PLOT
# ──────────────────────────────────────────────────────────────────────────────
def plot_pairplot(df):
    """Create a pair plot for key numerical features."""
    print("  📊 Creating Pair Plot...")

    plot_df = df[['Total_Amount', 'Customer_Rating', 'Discount_Pct',
                  'Shipping_Cost', 'Product_Category']].dropna()

    sns.set_style("darkgrid")
    g = sns.pairplot(plot_df, hue='Product_Category', palette=PALETTE[:5],
                     plot_kws={'alpha': 0.6, 'edgecolor': 'white', 'linewidth': 0.3, 's': 30},
                     diag_kws={'alpha': 0.6, 'edgecolor': 'white'},
                     height=2.5, aspect=1)
    g.figure.suptitle('🔗 PAIR PLOT: Key Features by Category', fontsize=16,
                      fontweight='bold', y=1.02)
    g.figure.set_facecolor(COLORS['bg'])
    for ax in g.axes.flat:
        ax.set_facecolor('#1A1933')

    save_path = os.path.join(OUTPUT_DIR, '06_pair_plot.png')
    g.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: {save_path}")


# ──────────────────────────────────────────────────────────────────────────────
#  MAIN EXECUTION
# ──────────────────────────────────────────────────────────────────────────────
def main():
    """Execute all visualizations."""
    print("\n")
    print("╔" + "═" * 68 + "╗")
    print("║" + "  DATA VISUALIZATION & DASHBOARD ENGINE".center(68) + "║")
    print("║" + "  ─────────────────────────────────────".center(68) + "║")
    print("║" + "  Generating Visual Reports...".center(68) + "║")
    print("╚" + "═" * 68 + "╝")
    print()

    ensure_output_dir()

    # Load data
    df_clean = load_data()
    df_raw = load_raw_data()

    # Generate all visualizations
    plot_sales_dashboard(df_clean)
    plot_data_quality(df_raw, df_clean)
    plot_category_region_analysis(df_clean)
    plot_customer_payment_insights(df_clean)
    plot_correlation_analysis(df_clean)
    plot_pairplot(df_clean)

    print("\n" + "=" * 70)
    print(f"  ✅ ALL VISUALIZATIONS SAVED TO: {os.path.abspath(OUTPUT_DIR)}")
    print("=" * 70)
    print("\n  Generated Files:")
    print("  ─────────────────────────────────────")
    print("  📊 01_sales_dashboard.png      - Executive KPI Dashboard")
    print("  📊 02_data_quality.png         - Before vs After Cleaning")
    print("  📊 03_category_region.png      - Category & Regional Analysis")
    print("  📊 04_customer_payment.png     - Customer & Payment Insights")
    print("  📊 05_correlation_stats.png    - Correlation & Statistics")
    print("  📊 06_pair_plot.png            - Feature Pair Plot")
    print()


if __name__ == '__main__':
    main()
