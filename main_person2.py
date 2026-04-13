# main_person2.py

import pandas as pd
from policy_baseline import run_baseline
from policy_meio import run_meio

print("=" * 60)
print("  MEIO PROJECT — Person 2: Policies & Optimization")
print("=" * 60)

# ── Run both policies at 95% service level ─────────────────
baseline_results, s_base, Q_base = run_baseline(service_level=0.95)
meio_results,     s_meio, Q_meio = run_meio(service_level=0.95)

# ── Compare results ────────────────────────────────────────
print("\n" + "=" * 60)
print("  COMPARISON: Baseline (s,Q) vs MEIO")
print("=" * 60)

comparison = pd.DataFrame({
    'Metric': ['Total Cost', 'Holding Cost', 'Stockout Cost', 'Fill Rate (%)'],
    'Baseline_(s,Q)': [
        baseline_results['Total_Cost'],
        baseline_results['Total_Holding'],
        baseline_results['Total_Stockout'],
        baseline_results['Overall_Fill_Rate'],
    ],
    'MEIO': [
        meio_results['Total_Cost'],
        meio_results['Total_Holding'],
        meio_results['Total_Stockout'],
        meio_results['Overall_Fill_Rate'],
    ]
})

# Calculate improvement
comparison['Improvement_(%)'] = round(
    (comparison['Baseline_(s,Q)'] - comparison['MEIO']) /
    comparison['Baseline_(s,Q)'] * 100, 2
)

print(comparison.to_string(index=False))

# ── Sensitivity analysis (90%, 95%, 99%) ───────────────────
print("\n" + "=" * 60)
print("  SENSITIVITY ANALYSIS")
print("=" * 60)

sensitivity_rows = []
for sl in [0.90, 0.95, 0.99]:
    r, _, _ = run_meio(service_level=sl)
    sensitivity_rows.append({
        'Service_Level': f"{int(sl*100)}%",
        'Total_Cost':    r['Total_Cost'],
        'Fill_Rate':     r['Overall_Fill_Rate'],
    })

sensitivity_df = pd.DataFrame(sensitivity_rows)
print(sensitivity_df.to_string(index=False))

# ── Save everything for Person 3 ───────────────────────────
comparison.to_csv("comparison_results.csv", index=False)
sensitivity_df.to_csv("sensitivity_results.csv", index=False)
baseline_results['Store_Results'].to_csv("baseline_store_results.csv", index=False)
meio_results['Store_Results'].to_csv("meio_store_results.csv", index=False)

print("\n✅ Results saved:")
print("  comparison_results.csv   → Person 3")
print("  sensitivity_results.csv  → Person 3")
print("  baseline_store_results.csv → Person 3")
print("  meio_store_results.csv     → Person 3")
print("\n✅ Simulation engine ready for Person 3!")