# config.py

import numpy as np

# ── Network structure ──────────────────────────────────────────
NUM_STORES = 3          # number of regional stores (echelon 2)
SIM_DURATION = 365      # simulation duration in days (1 year)
RANDOM_SEED = 42

# ── Demand parameters (per store, per day) ────────────────────
# Normally distributed daily demand
DEMAND_MEAN = [50, 40, 60]        # mean demand per store
DEMAND_STD  = [10,  8, 12]        # std deviation per store

# ── Lead times (in days) ──────────────────────────────────────
# Lead time from DC to each store (uniform distribution)
LEAD_TIME_MIN = [2, 3, 2]         # min lead time per store
LEAD_TIME_MAX = [5, 6, 4]         # max lead time per store

# Lead time from supplier to DC
DC_LEAD_TIME_MIN = 1
DC_LEAD_TIME_MAX = 3

# ── Cost parameters ───────────────────────────────────────────
HOLDING_COST_DC    = 0.5   # cost per unit per day at DC
HOLDING_COST_STORE = [1.0, 1.2, 0.9]  # cost per unit per day per store

STOCKOUT_COST_STORE = [10.0, 12.0, 9.0]  # penalty per unit per day

# ── Initial inventory levels ──────────────────────────────────
INITIAL_INVENTORY_DC    = 500
INITIAL_INVENTORY_STORE = [150, 120, 180]