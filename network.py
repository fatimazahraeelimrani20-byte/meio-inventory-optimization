# network.py

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from config import *

def build_network():
    """
    Build the 2-echelon directed graph:
    Supplier → DC → Store_1, Store_2, Store_3
    """
    G = nx.DiGraph()

    # Add nodes
    G.add_node("Supplier", layer=0)
    G.add_node("DC",       layer=1)
    for i in range(NUM_STORES):
        G.add_node(f"Store_{i+1}", layer=2)

    # Add edges with attributes
    G.add_edge("Supplier", "DC",
               lead_time=f"{DC_LEAD_TIME_MIN}-{DC_LEAD_TIME_MAX}d",
               holding_cost=HOLDING_COST_DC)

    for i in range(NUM_STORES):
        G.add_edge("DC", f"Store_{i+1}",
                   lead_time=f"{LEAD_TIME_MIN[i]}-{LEAD_TIME_MAX[i]}d",
                   holding_cost=HOLDING_COST_STORE[i])

    return G


def visualize_network(G):
    """
    Draw the supply chain network with node colors and edge labels.
    """
    # Position nodes manually for a clean layout
    pos = {
        "Supplier": (0, 1),
        "DC":       (2, 1),
        "Store_1":  (4, 2),
        "Store_2":  (4, 1),
        "Store_3":  (4, 0),
    }

    # Node colors by echelon
    color_map = {
        "Supplier": "#e74c3c",   # red
        "DC":       "#2980b9",   # blue
        "Store_1":  "#27ae60",   # green
        "Store_2":  "#27ae60",
        "Store_3":  "#27ae60",
    }
    node_colors = [color_map[n] for n in G.nodes()]

    # Edge labels: show lead times
    edge_labels = {
        (u, v): f"LT: {d['lead_time']}\nHC: {d['holding_cost']}"
        for u, v, d in G.edges(data=True)
    }

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_title("2-Echelon Supply Chain Network (MEIO)", fontsize=16, fontweight='bold')

    nx.draw_networkx_nodes(G, pos, node_color=node_colors,
                           node_size=2000, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=10,
                            font_color='white', font_weight='bold', ax=ax)
    nx.draw_networkx_edges(G, pos, arrows=True,
                           arrowsize=20, width=2,
                           edge_color='#555', ax=ax)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels,
                                 font_size=8, ax=ax)

    # Legend
    patches = [
        mpatches.Patch(color="#e74c3c", label="Supplier (Echelon 0)"),
        mpatches.Patch(color="#2980b9", label="DC (Echelon 1)"),
        mpatches.Patch(color="#27ae60", label="Stores (Echelon 2)"),
    ]
    ax.legend(handles=patches, loc='upper left')
    ax.axis('off')
    plt.tight_layout()
    plt.savefig("network_graph.png", dpi=150)
    plt.show()
    print("✅ Network graph saved.")


if __name__ == "__main__":
    G = build_network()
    visualize_network(G)