# main.py

from data_generator import generate_demand_data, generate_lead_time_data, compute_summary_stats
from network import build_network, visualize_network
from simulation import SupplyChainSimulation

print("📦 MEIO Project — Person 1: Setup & Simulation\n")

# 1. Generate & save dataset
print("Step 1: Generating data...")
demand_df = generate_demand_data()
lt_df     = generate_lead_time_data()
stats_df  = compute_summary_stats(demand_df)
demand_df.to_csv("demand_data.csv")
lt_df.to_csv("lead_time_data.csv")
stats_df.to_csv("stats_summary.csv")
print("  ✅ demand_data.csv, lead_time_data.csv, stats_summary.csv saved\n")

# 2. Build & visualize network
print("Step 2: Building network graph...")
G = build_network()
visualize_network(G)
print("  ✅ network_graph.png saved\n")

# 3. Run a test simulation
print("Step 3: Running simulation (default parameters)...")
reorder_points   = [200, 80, 70, 90]
order_quantities = [300, 150, 130, 160]

sim = SupplyChainSimulation(reorder_points, order_quantities)
sim.run()
results = sim.get_results()

print(f"  Total Cost   : {results['Total_Cost']}")
print(f"  Fill Rate    : {results['Overall_Fill_Rate']}%")
print(results['Store_Results'].to_string(index=False))
print("\n✅ Simulation engine ready for Person 2!")