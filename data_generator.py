# data_generator.py

import numpy as np
import pandas as pd
from config import *

def generate_demand_data():
    """
    Generate daily stochastic demand for each store over SIM_DURATION days.
    Returns a DataFrame: rows = days, columns = Store_1, Store_2, Store_3
    """
    np.random.seed(RANDOM_SEED)

    data = {}
    for i in range(NUM_STORES):
        # Normal distribution, clipped at 0 (no negative demand)
        demand = np.random.normal(
            loc=DEMAND_MEAN[i],
            scale=DEMAND_STD[i],
            size=SIM_DURATION
        )
        demand = np.clip(demand, 0, None).round().astype(int)
        data[f'Store_{i+1}'] = demand

    df = pd.DataFrame(data)
    df.index.name = 'Day'
    df.index = df.index + 1  # days start at 1
    return df


def generate_lead_time_data():
    """
    Generate random lead times for each replenishment order.
    Returns a DataFrame with 100 sample lead times per store and DC.
    """
    np.random.seed(RANDOM_SEED + 1)

    data = {}
    for i in range(NUM_STORES):
        lead_times = np.random.randint(
            low=LEAD_TIME_MIN[i],
            high=LEAD_TIME_MAX[i] + 1,
            size=100  # 100 possible replenishment events
        )
        data[f'Store_{i+1}_LT'] = lead_times

    # DC lead times
    data['DC_LT'] = np.random.randint(
        low=DC_LEAD_TIME_MIN,
        high=DC_LEAD_TIME_MAX + 1,
        size=100
    )

    df = pd.DataFrame(data)
    return df


def compute_summary_stats(demand_df):
    """
    Compute summary statistics — useful for Person 2's policy calculations.
    """
    stats = pd.DataFrame({
        'Mean_Demand':  demand_df.mean(),
        'Std_Demand':   demand_df.std(),
        'Max_Demand':   demand_df.max(),
        'Min_Demand':   demand_df.min(),
    })
    return stats


if __name__ == "__main__":
    demand_df = generate_demand_data()
    lt_df     = generate_lead_time_data()
    stats_df  = compute_summary_stats(demand_df)

    print("=== Demand Data (first 5 days) ===")
    print(demand_df.head())
    print("\n=== Lead Time Samples ===")
    print(lt_df.head())
    print("\n=== Summary Stats ===")
    print(stats_df)

    # Save for teammates
    demand_df.to_csv("demand_data.csv")
    lt_df.to_csv("lead_time_data.csv")
    stats_df.to_csv("stats_summary.csv")
    print("\n✅ Data saved to CSV files.")