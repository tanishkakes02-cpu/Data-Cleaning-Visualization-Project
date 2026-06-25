"""
=============================================================================
 MAIN RUNNER — Data Cleaning & Visualization Project
 ────────────────────────────────────────────────────
 Run this file to execute the full pipeline:
   1. Clean & preprocess the raw sales dataset
   2. Generate all visualizations & dashboards
=============================================================================

 Usage:
   python main.py           → Run full pipeline (clean + visualize)
   python main.py --clean   → Run only data cleaning
   python main.py --viz     → Run only visualizations (requires cleaned data)
=============================================================================
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from src.data_cleaning import main as run_cleaning
from src.data_visualization import main as run_visualization


def print_banner():
    """Print project banner."""
    print()
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  📊 DATA CLEANING & VISUALIZATION PROJECT".center(68) + "║")
    print("║" + "  ═══════════════════════════════════════".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("║" + "  E-Commerce Sales Data Analysis Pipeline".center(68) + "║")
    print("║" + "  ─────────────────────────────────────────".center(68) + "║")
    print("║" + "  • Data Cleaning & Preprocessing".center(68) + "║")
    print("║" + "  • Statistical Analysis".center(68) + "║")
    print("║" + "  • Visual Dashboard Generation".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "═" * 68 + "╝")
    print()


def main():
    """Execute the full data pipeline."""
    print_banner()

    args = sys.argv[1:]

    if '--clean' in args:
        print("  🔧 Running Data Cleaning only...")
        run_cleaning()

    elif '--viz' in args:
        print("  📊 Running Visualizations only...")
        run_visualization()

    else:
        print("  🚀 Running Full Pipeline (Cleaning → Visualization)...\n")
        print("  " + "─" * 60)
        print("  PHASE 1: DATA CLEANING & PREPROCESSING")
        print("  " + "─" * 60)
        run_cleaning()

        print("\n")
        print("  " + "─" * 60)
        print("  PHASE 2: DATA VISUALIZATION & DASHBOARDS")
        print("  " + "─" * 60)
        run_visualization()

        print()
        print("╔" + "═" * 68 + "╗")
        print("║" + "  🎉 FULL PIPELINE COMPLETE!".center(68) + "║")
        print("║" + " " * 68 + "║")
        print("║" + "  Outputs:".center(68) + "║")
        print("║" + "  📁 data/cleaned/  → Cleaned dataset".center(68) + "║")
        print("║" + "  📁 reports/       → Cleaning report & charts".center(68) + "║")
        print("║" + " " * 68 + "║")
        print("╚" + "═" * 68 + "╝")


if __name__ == '__main__':
    main()
