import streamlit as st
import pandas as pd
import numpy as np
import numpy_financial as npf
import plotly.graph_objects as go
import plotly.express as px

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Commercial Microgrid Optimiser",
    page_icon="⚡",
    layout="wide"
)

# ── Load pre-computed data ─────────────────────────────────────
import os
BASE_DIR = os.path.dirname(__file__)
RESULTS_DIR = os.path.join(BASE_DIR, "results")

@st.cache_data
def load_data():
    hourly  = pd.read_csv(os.path.join(RESULTS_DIR, "simulation_hourly.csv"),
                          parse_dates=['datetime'])
    cashflow = pd.read_csv(os.path.join(RESULTS_DIR, "cashflow_20yr.csv"))
    summary  = pd.read_csv(os.path.join(RESULTS_DIR, "summary_metrics.csv"))
    return hourly, cashflow, summary

hourly, cashflow, summary = load_data()

# ── Title ──────────────────────────────────────────────────────
st.title("⚡ Commercial Microgrid Optimiser")
st.caption("100 kWp PV + 200 kWh LFP BESS | Ansbach, Germany | 2023 data")

st.divider()

# ── KPI row ────────────────────────────────────────────────────
net_profit_20y = cashflow['cumulative'].iloc[-1]

col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("Year-1 Savings",    f"€{summary['annual_savings_eur'].iloc[0]:,.0f}")
col2.metric("Self-Sufficiency",  f"{summary['self_sufficiency_pct'].iloc[0]:.1f}%")
col3.metric("20-Year Net Profit", f"€{net_profit_20y:,.0f}")
col4.metric("NPV (20yr, 5%)",    f"€{summary['npv_eur'].iloc[0]:,.0f}")
col5.metric("IRR",               f"{summary['irr_pct'].iloc[0]:.1f}%")
col6.metric("Simple Payback",    f"{summary['simple_payback_yr'].iloc[0]:.1f} yrs")

st.divider()

# ── Tabs ───────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["Energy Flow", "Financial Model", "Hourly Detail"])

# ── Tab 1: Energy flow ─────────────────────────────────────────
with tab1:
    st.subheader("Annual Energy Balance")

    total_load   = hourly['load_kw'].sum()
    pv_to_load   = hourly['pv_to_load'].sum()
    bess_to_load = hourly['bess_to_load'].sum()
    grid_import  = hourly['grid_to_load'].sum()
    pv_to_bess   = hourly['pv_to_bess'].sum()
    pv_to_grid   = hourly['pv_to_grid'].sum()
    grid_to_bess = hourly['grid_to_bess'].sum()

    c1, c2 = st.columns(2)

    with c1:
        fig = go.Figure(go.Pie(
            labels=['PV direct', 'BESS discharge', 'Grid import'],
            values=[pv_to_load, bess_to_load, grid_import],
            hole=0.45,
            marker_colors=['#f59e0b', '#3b82f6', '#6b7280']
        ))
        fig.update_layout(title="Load covered by source", height=350)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        monthly = hourly.copy()
        monthly['month'] = pd.to_datetime(monthly['datetime']).dt.month
        monthly_grp = monthly.groupby('month').agg(
            pv_to_load=('pv_to_load','sum'),
            bess_to_load=('bess_to_load','sum'),
            grid_import=('grid_to_load','sum')
        ).reset_index()

        fig2 = go.Figure()
        fig2.add_bar(x=monthly_grp['month'], y=monthly_grp['pv_to_load'],
                     name='PV direct', marker_color='#f59e0b')
        fig2.add_bar(x=monthly_grp['month'], y=monthly_grp['bess_to_load'],
                     name='BESS', marker_color='#3b82f6')
        fig2.add_bar(x=monthly_grp['month'], y=monthly_grp['grid_import'],
                     name='Grid', marker_color='#6b7280')
        fig2.update_layout(barmode='stack', title="Monthly energy sources (kWh)",
                           height=350, xaxis_title="Month", yaxis_title="kWh")
        st.plotly_chart(fig2, use_container_width=True)

# ── Tab 2: Financial model ─────────────────────────────────────
with tab2:
    st.subheader("20-Year Cash Flow Projection")

    fig3 = go.Figure()
    fig3.add_bar(x=cashflow['year'], y=cashflow['net_cf'],
                 name='Annual net cash flow', marker_color='#3b82f6')
    fig3.add_scatter(x=cashflow['year'], y=cashflow['cumulative'],
                     name='Cumulative', mode='lines+markers',
                     line=dict(color='#f59e0b', width=2))
    fig3.add_hline(y=0, line_dash='dash', line_color='red', opacity=0.5)
    fig3.update_layout(title="Cash flow over project lifetime",
                       height=400, xaxis_title="Year", yaxis_title="EUR")
    st.plotly_chart(fig3, use_container_width=True)

    st.dataframe(cashflow.style.format({
        'savings': '€{:,.0f}', 'om': '€{:,.0f}',
        'replacement': '€{:,.0f}', 'net_cf': '€{:,.0f}',
        'cumulative': '€{:,.0f}'
    }), use_container_width=True)

# ── Tab 3: Hourly detail ───────────────────────────────────────
with tab3:
    st.subheader("Hourly Simulation Detail")

    week = st.slider("Select week of year", 1, 52, 28)
    start_hr = (week - 1) * 168
    end_hr   = start_hr + 168
    week_df  = hourly.iloc[start_hr:end_hr]

    fig4 = go.Figure()
    fig4.add_scatter(x=week_df['datetime'], y=week_df['load_kw'],
                     name='Load', line=dict(color='#1f2937', width=1.5))
    fig4.add_scatter(x=week_df['datetime'], y=week_df['pv_kw'],
                     name='PV', line=dict(color='#f59e0b', width=1.5))
    fig4.add_scatter(x=week_df['datetime'], y=week_df['soc_pct'],
                     name='SoC %', line=dict(color='#3b82f6', dash='dot'),
                     yaxis='y2')
    fig4.update_layout(
        title=f"Week {week} — load, PV and battery SoC",
        height=400,
        yaxis=dict(title='kW'),
        yaxis2=dict(title='SoC %', overlaying='y', side='right', range=[0, 100])
    )
    st.plotly_chart(fig4, use_container_width=True)

# ── Footer ─────────────────────────────────────────────────────
st.divider()
st.caption(
    "Built by Abhishekkumar Prakashkumar Panchal, M.Eng. Smart Energy Systems | "
    "[LinkedIn](https://www.linkedin.com/in/abhishekkumar-prakashkumar-panchal) | "
    "[GitHub](https://github.com/Abhishek1268/PV-BESS-feasibility-tool) | "
    "abhishekpanchal3041@gmail.com"
)