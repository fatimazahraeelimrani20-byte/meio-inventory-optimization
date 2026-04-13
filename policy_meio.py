# policy_meio.py

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm
from config import *
from simulation import SupplyChainSimulation


def total_cost_function(safety_stocks, service_level):
    """
    Objective function to MINIMIZE:
    Total holding cost across all nodes given safety stock levels.
    
    safety_stocks = [ss_DC, ss_Store1, ss_Store2, ss_Store3]
    """
    ss_dc = safety_stocks[0]
    ss_stores = safety_stocks[1:]
    
    # Holding cost = safety_stock * holding_cost_per_unit
    cost_dc = ss_dc * HOLDING_COST_DC
    
    cost_stores = sum(
        ss_stores[i] * HOLDING_COST_STORE[i]
        for i in range(NUM_STORES)
    )
    
    total = cost_dc + cost_stores
    return total


def service_level_constraint(safety_stocks, target_service_level, store_index):
    """
    Constraint: fill rate for each store must be >= target service level.
    
    Fill rate approximation:
    Φ(ss / (std * sqrt(lead_time))) >= target_service_level
    
    Returns value >= 0 if constraint is satisfied.
    """
    ss = safety_stocks[store_index + 1]  # +1 because index 0 = DC
    
    std_d  = DEMAND_STD[store_index]
    avg_lt = (LEAD_TIME_MIN[store_index] + LEAD_TIME_MAX[store_index]) / 2
    
    # Normalize safety stock
    denominator = std_d * np.sqrt(avg_lt)
    if denominator == 0:
        return 1.0
    
    achieved_service = norm.cdf(ss / denominator)
    
    # Must be >= 0 for constraint to be satisfied
    return achieved_service - target_service_level


def run_meio_optimization(service_level=0.95):
    """
    Run convex optimization to find optimal safety stocks.
    Minimizes total holding cost subject to service level constraints.
    """
    print(f"\n=== MEIO Optimization — Target Service Level: {service_level*100}% ===")
    
    # Initial guess: simple safety stocks
    z = norm.ppf(service_level)
    
    x0 = []
    # DC initial guess
    dc_std = np.sqrt(sum([s**2 for s in DEMAND_STD]))
    dc_lt  = (DC_LEAD_TIME_MIN + DC_LEAD_TIME_MAX) / 2
    x0.append(z * dc_std * np.sqrt(dc_lt))
    
    # Stores initial guess
    for i in range(NUM_STORES):
        avg_lt = (LEAD_TIME_MIN[i] + LEAD_TIME_MAX[i]) / 2
        x0.append(z * DEMAND_STD[i] * np.sqrt(avg_lt))
    
    x0 = np.array(x0)
    
    # Bounds: safety stocks must be >= 0
    bounds = [(0, None)] * (NUM_STORES + 1)
    
    # Constraints: service level for each store
    constraints = [
        {
            'type': 'ineq',
            'fun': service_level_constraint,
            'args': (service_level, i)
        }
        for i in range(NUM_STORES)
    ]
    
    # Run optimization
    result = minimize(
        total_cost_function,
        x0,
        args=(service_level,),
        method='SLSQP',
        bounds=bounds,
        constraints=constraints,
        options={'ftol': 1e-9, 'maxiter': 1000}
    )
    
    if result.success:
        print(f"✅ Optimization successful!")
    else:
        print(f"⚠️ Optimization warning: {result.message}")
    
    optimal_ss = result.x
    
    print(f"\nOptimal Safety Stocks:")
    print(f"  DC       : {round(optimal_ss[0], 1)}")
    for i in range(NUM_STORES):
        print(f"  Store_{i+1} : {round(optimal_ss[i+1], 1)}")
    print(f"\nMinimum Holding Cost: {round(result.fun, 2)}")
    
    return optimal_ss


def safety_stocks_to_policy(optimal_ss):
    """
    Convert optimal safety stocks to (s,Q) parameters for simulation.
    """
    reorder_points   = []
    order_quantities = []
    
    # DC
    dc_mean = sum(DEMAND_MEAN)
    dc_lt   = (DC_LEAD_TIME_MIN + DC_LEAD_TIME_MAX) / 2
    dc_s    = int(dc_mean * dc_lt + optimal_ss[0])
    dc_Q    = int(dc_mean * 14)
    reorder_points.append(dc_s)
    order_quantities.append(dc_Q)
    
    # Stores
    for i in range(NUM_STORES):
        avg_lt = (LEAD_TIME_MIN[i] + LEAD_TIME_MAX[i]) / 2
        s = int(DEMAND_MEAN[i] * avg_lt + optimal_ss[i+1])
        Q = int(DEMAND_MEAN[i] * 14)
        reorder_points.append(s)
        order_quantities.append(Q)
    
    return reorder_points, order_quantities


def run_meio(service_level=0.95):
    """Run simulation with MEIO optimized policy and return results."""
    
    optimal_ss = run_meio_optimization(service_level)
    reorder_points, order_quantities = safety_stocks_to_policy(optimal_ss)
    
    print("\nRunning simulation with MEIO policy...")
    sim = SupplyChainSimulation(reorder_points, order_quantities)
    sim.run()
    results = sim.get_results()
    
    print(f"\n=== MEIO RESULTS ===")
    print(f"Total Cost      : {results['Total_Cost']}")
    print(f"Holding Cost    : {results['Total_Holding']}")
    print(f"Stockout Cost   : {results['Total_Stockout']}")
    print(f"Fill Rate       : {results['Overall_Fill_Rate']}%")
    print(f"\n--- Per Store ---")
    print(results['Store_Results'].to_string(index=False))
    
    return results, reorder_points, order_quantities


if __name__ == "__main__":
    results, s, Q = run_meio(service_level=0.95)