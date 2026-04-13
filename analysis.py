# analysis.py

import pandas as pd
import numpy as np

def load_all_results():
    """Load all CSV files from Person 2."""
    
    comparison  = pd.read_csv("comparison_results.csv")
    sensitivity = pd.read_csv("sensitivity_results.csv")
    baseline    = pd.read_csv("baseline_store_results.csv")
    meio        = pd.read_csv("meio_store_results.csv")
    
    return comparison, sensitivity, baseline, meio


def print_full_analysis():
    """Print complete analysis of results."""
    
    comparison, sensitivity, baseline, meio = load_all_results()
    
    print("=" * 60)
    print("  FULL ANALYSIS REPORT")
    print("=" * 60)
    
    # ── Overall comparison ────────────────────────────────
    print("\n📊 1. BASELINE vs MEIO COMPARISON")
    print("-" * 60)
    print(comparison.to_string(index=False))
    
    # Best metric
    cost_improvement = comparison[
        comparison['Metric'] == 'Total Cost'
    ]['Improvement_(%)'].values[0]
    
    print(f"\n✅ MEIO reduces total cost by {cost_improvement}%")
    
    # ── Per store analysis ────────────────────────────────
    print("\n📊 2. PER STORE ANALYSIS")
    print("-" * 60)
    print("\nBaseline (s,Q):")
    print(baseline.to_string(index=False))
    print("\nMEIO:")
    print(meio.to_string(index=False))
    
    # ── Sensitivity analysis ──────────────────────────────
    print("\n📊 3. SENSITIVITY ANALYSIS (Service Level Impact)")
    print("-" * 60)
    print(sensitivity.to_string(index=False))
    
    # Find best service level
    best = sensitivity.loc[sensitivity['Total_Cost'].idxmin()]
    print(f"\n✅ Best cost-service tradeoff at: {best['Service_Level']}")
    
    return comparison, sensitivity, baseline, meio


if __name__ == "__main__":
    comparison, sensitivity, baseline, meio = print_full_analysis()
    print("\n✅ Analysis complete!")