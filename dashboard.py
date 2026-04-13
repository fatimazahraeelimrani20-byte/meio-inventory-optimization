# dashboard.py

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import base64
import os


def load_data():
    """Load all results."""
    comparison  = pd.read_csv("comparison_results.csv")
    sensitivity = pd.read_csv("sensitivity_results.csv")
    baseline    = pd.read_csv("baseline_store_results.csv")
    meio        = pd.read_csv("meio_store_results.csv")
    return comparison, sensitivity, baseline, meio


def build_dashboard():
    """Build the full interactive dashboard."""
    
    comparison, sensitivity, baseline, meio = load_data()
    
    # ── Colors ────────────────────────────────────────────
    COLOR_BASELINE = "#e74c3c"   # red
    COLOR_MEIO     = "#2980b9"   # blue
    COLOR_BG       = "#f8f9fa"
    
    # ── Create subplot layout ─────────────────────────────
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            "💰 Total Cost: Baseline vs MEIO",
            "📈 Fill Rate: Baseline vs MEIO",
            "🏪 Per Store — Holding Cost",
            "🏪 Per Store — Fill Rate",
            "📉 Cost-Service Curve",
            "📋 Summary Table",
        ),
        specs=[
            [{"type": "bar"},    {"type": "bar"}],
            [{"type": "bar"},    {"type": "bar"}],
            [{"type": "scatter"},{"type": "table"}],
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.1,
    )
    
    # ── Chart 1: Total Cost Comparison ────────────────────
    cost_data = comparison[comparison['Metric'].isin([
        'Total Cost', 'Holding Cost', 'Stockout Cost'
    ])]
    
    fig.add_trace(go.Bar(
        name="Baseline (s,Q)",
        x=cost_data['Metric'],
        y=cost_data['Baseline_(s,Q)'],
        marker_color=COLOR_BASELINE,
        text=cost_data['Baseline_(s,Q)'],
        textposition='outside',
        showlegend=True,
    ), row=1, col=1)
    
    fig.add_trace(go.Bar(
        name="MEIO",
        x=cost_data['Metric'],
        y=cost_data['MEIO'],
        marker_color=COLOR_MEIO,
        text=cost_data['MEIO'],
        textposition='outside',
        showlegend=True,
    ), row=1, col=1)
    
    # ── Chart 2: Fill Rate Comparison ─────────────────────
    fill_data = comparison[comparison['Metric'] == 'Fill Rate (%)']
    
    fig.add_trace(go.Bar(
        name="Baseline Fill Rate",
        x=["Fill Rate (%)"],
        y=fill_data['Baseline_(s,Q)'].values,
        marker_color=COLOR_BASELINE,
        text=fill_data['Baseline_(s,Q)'].values,
        textposition='outside',
        showlegend=False,
    ), row=1, col=2)
    
    fig.add_trace(go.Bar(
        name="MEIO Fill Rate",
        x=["Fill Rate (%)"],
        y=fill_data['MEIO'].values,
        marker_color=COLOR_MEIO,
        text=fill_data['MEIO'].values,
        textposition='outside',
        showlegend=False,
    ), row=1, col=2)
    
    # Add 95% target line
    fig.add_hline(
        y=95, line_dash="dash",
        line_color="green",
        annotation_text="95% Target",
        row=1, col=2
    )
    
    # ── Chart 3: Per Store Holding Cost ───────────────────
    stores = baseline['Node'].values
    
    fig.add_trace(go.Bar(
        name="Baseline",
        x=stores,
        y=baseline['Holding_Cost'],
        marker_color=COLOR_BASELINE,
        showlegend=False,
    ), row=2, col=1)
    
    fig.add_trace(go.Bar(
        name="MEIO",
        x=stores,
        y=meio['Holding_Cost'],
        marker_color=COLOR_MEIO,
        showlegend=False,
    ), row=2, col=1)
    
    # ── Chart 4: Per Store Fill Rate ──────────────────────
    fig.add_trace(go.Bar(
        name="Baseline",
        x=stores,
        y=baseline['Fill_Rate'],
        marker_color=COLOR_BASELINE,
        showlegend=False,
    ), row=2, col=2)
    
    fig.add_trace(go.Bar(
        name="MEIO",
        x=stores,
        y=meio['Fill_Rate'],
        marker_color=COLOR_MEIO,
        showlegend=False,
    ), row=2, col=2)
    
    # ── Chart 5: Cost-Service Curve ───────────────────────
    fig.add_trace(go.Scatter(
        x=sensitivity['Service_Level'],
        y=sensitivity['Total_Cost'],
        mode='lines+markers',
        name="Cost-Service Curve",
        line=dict(color=COLOR_MEIO, width=3),
        marker=dict(size=10),
        text=[f"Fill Rate: {r}%" for r in sensitivity['Fill_Rate']],
        hovertemplate=(
            "Service Level: %{x}<br>"
            "Total Cost: %{y}<br>"
            "%{text}<extra></extra>"
        ),
        showlegend=False,
    ), row=3, col=1)
    
    # ── Chart 6: Summary Table ────────────────────────────
    improvement = comparison['Improvement_(%)'].values
    
    fig.add_trace(go.Table(
        header=dict(
            values=["<b>Metric</b>",
                    "<b>Baseline (s,Q)</b>",
                    "<b>MEIO</b>",
                    "<b>Improvement</b>"],
            fill_color="#2c3e50",
            font=dict(color="white", size=12),
            align="center",
        ),
        cells=dict(
            values=[
                comparison['Metric'],
                comparison['Baseline_(s,Q)'],
                comparison['MEIO'],
                [f"{v}%" for v in comparison['Improvement_(%)']],
            ],
            fill_color=[
                [COLOR_BG] * len(comparison),
                [COLOR_BASELINE] * len(comparison),
                [COLOR_MEIO] * len(comparison),
                ["#27ae60" if v > 0 else "#e74c3c"
                 for v in comparison['Improvement_(%)']],
            ],
            font=dict(color=["black","white","white","white"], size=11),
            align="center",
            height=30,
        )
    ), row=3, col=2)
    
    # ── Layout ────────────────────────────────────────────
    fig.update_layout(
        title=dict(
            text="📦 MEIO Inventory Optimization Dashboard<br>"
                 "<sup>Baseline (s,Q) Policy vs MEIO Optimization</sup>",
            x=0.5,
            font=dict(size=20)
        ),
        height=1100,
        barmode='group',
        plot_bgcolor=COLOR_BG,
        paper_bgcolor="white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        font=dict(family="Arial", size=11),
    )
    
    # ── Save dashboard ────────────────────────────────────
    fig.write_html("dashboard.html")
    print("✅ Dashboard saved as dashboard.html")
    
    # Also save as image
    try:
        fig.write_image("dashboard.png")
        print("✅ Dashboard image saved as dashboard.png")
    except:
        print("ℹ️ To save as image, run: pip install kaleido")
    
    fig.show()
    return fig


if __name__ == "__main__":
    build_dashboard()