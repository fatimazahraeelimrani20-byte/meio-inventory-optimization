# policy_baseline.py

import numpy as np
import pandas as pd
from config import *
from simulation import SupplyChainSimulation

def compute_baseline_policy(service_level=0.95):
    """
    Compute classic (s,Q) policy parameters for each store and DC.
    
    s = reorder point = average demand during lead time + safety stock
    Q = order quantity = Economic Order Quantity (EOQ)
    """
    
    # Load stats from Person 1
    stats = pd.read_csv("stats_summary.csv", index_col=0)
    
    reorder_points   = []
    order_quantities = []
    
    # Z-score for service level
    # 90% → 1.28, 95% → 1.645, 99% → 2.33
    from scipy.stats import norm
    z = norm.ppf(service_level)
    
    print(f"\n=== Baseline (s,Q) Policy — Service Level: {service_level*100}% ===")
    print(f"Z-score: {round(z, 3)}\n")
    
    # ── DC parameters ─────────────────────────────────────────
    # DC serves all stores — total demand
    dc_mean_demand = sum(DEMAND_MEAN)
    dc_std_demand  = np.sqrt(sum([s**2 for s in DEMAND_STD]))
    dc_lead_time   = (DC_LEAD_TIME_MIN + DC_LEAD_TIME_MAX) / 2  # avg lead time
    
    # Safety stock formula: z * std * sqrt(lead time)
    dc_safety_stock = z * dc_std_demand * np.sqrt(dc_lead_time)
    
    # Reorder point: avg demand during lead time + safety stock
    dc_reorder_point = (dc_mean_demand * dc_lead_time) + dc_safety_stock
    
    # Order quantity (simple: 2 weeks of supply)
    dc_order_qty = dc_mean_demand * 14
    
    reorder_points.append(int(dc_reorder_point))
    order_quantities.append(int(dc_order_qty))
    
    print(f"DC:")
    print(f"  Reorder Point (s) = {int(dc_reorder_point)}")
    print(f"  Order Quantity (Q) = {int(dc_order_qty)}")
    print(f"  Safety Stock = {int(dc_safety_stock)}\n")
    
    # ── Store parameters ──────────────────────────────────────
    for i in range(NUM_STORES):
        mean_d  = DEMAND_MEAN[i]
        std_d   = DEMAND_STD[i]
        avg_lt  = (LEAD_TIME_MIN[i] + LEAD_TIME_MAX[i]) / 2
        
        # Safety stock
        safety_stock = z * std_d * np.sqrt(avg_lt)
        
        # Reorder point
        reorder_point = (mean_d * avg_lt) + safety_stock
        
        # Order quantity (2 weeks of supply)
        order_qty = mean_d * 14
        
        reorder_points.append(int(reorder_point))
        order_quantities.append(int(order_qty))
        
        print(f"Store_{i+1}:")
        print(f"  Reorder Point (s) = {int(reorder_point)}")
        print(f"  Order Quantity (Q) = {int(order_qty)}")
        print(f"  Safety Stock = {int(safety_stock)}\n")
    
    return reorder_points, order_quantities


def run_baseline(service_level=0.95):
    """Run simulation with baseline (s,Q) policy and return results."""
    
    reorder_points, order_quantities = compute_baseline_policy(service_level)
    
    print("Running simulation with baseline (s,Q) policy...")
    sim = SupplyChainSimulation(reorder_points, order_quantities)
    sim.run()
    results = sim.get_results()
    
    print(f"\n=== BASELINE RESULTS ===")
    print(f"Total Cost      : {results['Total_Cost']}")
    print(f"Holding Cost    : {results['Total_Holding']}")
    print(f"Stockout Cost   : {results['Total_Stockout']}")
    print(f"Fill Rate       : {results['Overall_Fill_Rate']}%")
    print(f"\n--- Per Store ---")
    print(results['Store_Results'].to_string(index=False))
    
    return results, reorder_points, order_quantities


if __name__ == "__main__":
    results, s, Q = run_baseline(service_level=0.95)