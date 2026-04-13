# simulation.py

import simpy
import numpy as np
import pandas as pd
from config import *

class InventoryNode:
    """Represents one node in the supply chain (DC or Store)."""

    def __init__(self, env, name, initial_inventory,
                 holding_cost, stockout_cost=0):
        self.env             = env
        self.name            = name
        self.inventory       = initial_inventory
        self.holding_cost    = holding_cost
        self.stockout_cost   = stockout_cost

        # Tracking metrics
        self.total_holding_cost  = 0
        self.total_stockout_cost = 0
        self.total_units_sold    = 0
        self.total_units_lost    = 0   # lost sales (stockouts)
        self.inventory_log       = []  # (day, inventory_level)


class SupplyChainSimulation:
    """
    Full 2-echelon SimPy simulation.
    Person 2 will call run() after injecting their policy parameters.
    """

    def __init__(self, reorder_points, order_quantities, env=None):
        """
        Parameters
        ----------
        reorder_points  : list of int — s values for [DC, Store1, Store2, Store3]
        order_quantities: list of int — Q values for [DC, Store1, Store2, Store3]
        """
        self.env   = env or simpy.Environment()
        self.rng   = np.random.default_rng(RANDOM_SEED)

        self.reorder_points   = reorder_points    # [s_DC, s_1, s_2, s_3]
        self.order_quantities = order_quantities  # [Q_DC, Q_1, Q_2, Q_3]

        # Create nodes
        self.dc = InventoryNode(
            self.env, "DC",
            INITIAL_INVENTORY_DC,
            HOLDING_COST_DC
        )
        self.stores = [
            InventoryNode(
                self.env, f"Store_{i+1}",
                INITIAL_INVENTORY_STORE[i],
                HOLDING_COST_STORE[i],
                STOCKOUT_COST_STORE[i]
            )
            for i in range(NUM_STORES)
        ]

        # Demand data (pre-generated, same as data_generator)
        self.demand_data = self._generate_demand()

    # ── Internal helpers ───────────────────────────────────────

    def _generate_demand(self):
        demand = {}
        for i in range(NUM_STORES):
            d = self.rng.normal(DEMAND_MEAN[i], DEMAND_STD[i], SIM_DURATION)
            demand[i] = np.clip(d, 0, None).round().astype(int)
        return demand

    def _lead_time(self, store_index=None):
        """Sample a random lead time for a store or DC."""
        if store_index is None:  # DC order from supplier
            return int(self.rng.integers(DC_LEAD_TIME_MIN, DC_LEAD_TIME_MAX + 1))
        return int(self.rng.integers(
            LEAD_TIME_MIN[store_index],
            LEAD_TIME_MAX[store_index] + 1
        ))

    # ── SimPy Processes ────────────────────────────────────────

    def store_process(self, store_index):
        """
        SimPy process for one store:
        - Each day: receive demand, sell units, record stockouts
        - Check (s,Q) policy: place order to DC if inventory < s
        """
        store = self.stores[store_index]
        s = self.reorder_points[store_index + 1]    # +1 because index 0 = DC
        Q = self.order_quantities[store_index + 1]

        while True:
            day = int(self.env.now)

            # 1. Daily demand
            demand = self.demand_data[store_index][day % SIM_DURATION]

            if store.inventory >= demand:
                store.inventory       -= demand
                store.total_units_sold += demand
            else:
                # Partial sale + stockout
                store.total_units_sold += store.inventory
                lost = demand - store.inventory
                store.total_units_lost += lost
                store.total_stockout_cost += lost * store.stockout_cost
                store.inventory = 0

            # 2. Holding cost for today
            store.total_holding_cost += store.inventory * store.holding_cost

            # 3. Log inventory
            store.inventory_log.append((day, store.inventory))

            # 4. Check reorder policy
            if store.inventory < s:
                # Place order to DC
                self.env.process(
                    self._replenish_store(store_index, Q)
                )

            yield self.env.timeout(1)  # advance 1 day

    def _replenish_store(self, store_index, quantity):
        """
        Replenishment order: DC ships to store after lead time.
        If DC doesn't have enough stock, ship what's available.
        """
        lt = self._lead_time(store_index)
        yield self.env.timeout(lt)   # wait for delivery

        # Check DC stock
        available = min(quantity, self.dc.inventory)
        self.dc.inventory             -= available
        self.stores[store_index].inventory += available

    def dc_process(self):
        """
        SimPy process for the DC:
        - Each day: record holding cost
        - Check (s,Q) policy: order from supplier if stock < s_DC
        """
        s_dc = self.reorder_points[0]
        Q_dc = self.order_quantities[0]

        while True:
            # Holding cost
            self.dc.total_holding_cost += (
                self.dc.inventory * self.dc.holding_cost
            )
            self.dc.inventory_log.append((int(self.env.now), self.dc.inventory))

            # Reorder from supplier
            if self.dc.inventory < s_dc:
                self.env.process(self._replenish_dc(Q_dc))

            yield self.env.timeout(1)

    def _replenish_dc(self, quantity):
        """Supplier → DC replenishment (infinite supplier assumed)."""
        lt = self._lead_time(store_index=None)
        yield self.env.timeout(lt)
        self.dc.inventory += quantity  # supplier has infinite stock

    # ── Run & Results ──────────────────────────────────────────

    def run(self):
        """Launch all processes and run the simulation."""
        self.env.process(self.dc_process())
        for i in range(NUM_STORES):
            self.env.process(self.store_process(i))
        self.env.run(until=SIM_DURATION)

    def get_results(self):
        """
        Return a clean results dict — Person 2 & 3 will use this.
        """
        total_holding  = self.dc.total_holding_cost
        total_stockout = 0
        total_sold     = 0
        total_lost     = 0

        store_results = []
        for s in self.stores:
            total_holding  += s.total_holding_cost
            total_stockout += s.total_stockout_cost
            total_sold     += s.total_units_sold
            total_lost     += s.total_units_lost
            fill_rate = (s.total_units_sold /
                         max(s.total_units_sold + s.total_units_lost, 1))
            avg_inv = np.mean([v for _, v in s.inventory_log])
            store_results.append({
                'Node':            s.name,
                'Fill_Rate':       round(fill_rate * 100, 2),
                'Avg_Inventory':   round(avg_inv, 1),
                'Holding_Cost':    round(s.total_holding_cost, 2),
                'Stockout_Cost':   round(s.total_stockout_cost, 2),
            })

        overall_fill = total_sold / max(total_sold + total_lost, 1)

        return {
            'Total_Cost':    round(total_holding + total_stockout, 2),
            'Total_Holding': round(total_holding, 2),
            'Total_Stockout':round(total_stockout, 2),
            'Overall_Fill_Rate': round(overall_fill * 100, 2),
            'Store_Results': pd.DataFrame(store_results),
            'DC_Inventory_Log':  self.dc.inventory_log,
            'Store_Inventory_Logs': [s.inventory_log for s in self.stores],
        }


# ── Quick test run ─────────────────────────────────────────────
if __name__ == "__main__":
    # Default (s,Q) parameters — Person 2 will replace these
    reorder_points   = [200, 80, 70, 90]   # [DC, S1, S2, S3]
    order_quantities = [300, 150, 130, 160]

    sim = SupplyChainSimulation(reorder_points, order_quantities)
    sim.run()
    results = sim.get_results()

    print(f"\n{'='*50}")
    print(f"  SIMULATION RESULTS (default s,Q policy)")
    print(f"{'='*50}")
    print(f"  Total Cost     : {results['Total_Cost']}")
    print(f"  Holding Cost   : {results['Total_Holding']}")
    print(f"  Stockout Cost  : {results['Total_Stockout']}")
    print(f"  Fill Rate      : {results['Overall_Fill_Rate']}%")
    print(f"\n--- Per Store ---")
    print(results['Store_Results'].to_string(index=False))