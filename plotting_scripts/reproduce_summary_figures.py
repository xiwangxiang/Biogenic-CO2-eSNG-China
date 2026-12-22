# -*- coding: utf-8 -*-
"""
Reproduce summary verification figures directly from the aggregated CSV tables in ../source_data/.

Usage:
    python plotting_scripts/reproduce_summary_figures.py

Outputs clean 300-DPI PNG verification charts in output_figures/ for Figures 2, 3, 4, 5, 6, and 7.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "source_data"
OUT = ROOT / "output_figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "axes.edgecolor": "#475569",
    "axes.linewidth": 0.7,
    "grid.color": "#E2E8F0",
    "grid.linewidth": 0.6,
})

COL_NO = "#235B8C"
COL_DAC = "#D9822B"
COL_BIO = "#0F766E"
COL_CORAL = "#C85A43"


def plot_fig2_summary():
    df_ac = pd.read_csv(DATA / "Fig2ac_Decadal_Gas_Supply_and_CO2_Prices.csv")
    df_b = pd.read_csv(DATA / "Fig2b_2060_Gas_Balance_Bridge.csv")
    df_d = pd.read_csv(DATA / "Fig2d_TableS5_35yr_Subsector_Cost_Decomposition.csv")

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.0), dpi=300)

    # Panel 1: CO2 shadow prices (Fig. 2c)
    ax = axes[0]
    for sc, col, ls in [("No-eSNG", COL_NO, ":"), ("eSNG-DAC", COL_DAC, "--"), ("eSNG-Bio", COL_BIO, "-")]:
        sub = df_ac[df_ac["scenario"] == sc]
        ax.plot(sub["milestone_year"], sub["net_co2_shadow_price_USD_t"], marker="o", lw=1.8, ls=ls, color=col, label=sc)
    ax.set_title("Fig. 2c: Net-CO$_2$ Shadow Price (2030–2060)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Shadow price (USD$_{2024}$ t$^{-1}$ CO$_2$)")
    ax.set_xlabel("Milestone year")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8)

    # Panel 2: 2060 gas-balance bridge (Fig. 2b, eSNG-Bio - eSNG-DAC)
    ax = axes[1]
    sub_b = df_b[df_b["comparison"] == "eSNG-Bio minus eSNG-DAC"]
    colors = [COL_BIO if v > 0 else COL_CORAL for v in sub_b["delta_2060_TWh_yr"]]
    ax.barh(sub_b["bridge_component"], sub_b["delta_2060_TWh_yr"], color=colors, alpha=0.88)
    ax.axvline(0, color="#334155", lw=0.8)
    ax.invert_yaxis()
    ax.set_title("Fig. 2b: 2060 Gas Shift (eSNG-Bio − eSNG-DAC)", fontsize=10, fontweight="bold")
    ax.set_xlabel("2060 shift (TWh yr$^{-1}$)")
    ax.tick_params(axis="y", labelsize=7.5)
    ax.grid(axis="x", ls="--")

    # Panel 3: Top PV subsector shifts (Fig. 2d)
    ax = axes[2]
    sub_d = df_d[df_d["subsector"] != "Total 35-year system cost (2025-2060)"].copy()
    sub_d = sub_d.reindex(sub_d["pv_Bio_minus_DAC_BUSD"].abs().sort_values(ascending=False).index).head(8)
    colors_d = [COL_NO if v > 0 else COL_DAC for v in sub_d["pv_Bio_minus_DAC_BUSD"]]
    ax.barh(sub_d["subsector"], sub_d["pv_Bio_minus_DAC_BUSD"], color=colors_d, alpha=0.88)
    ax.axvline(0, color="#334155", lw=0.8)
    ax.invert_yaxis()
    ax.set_title("Fig. 2d: 35-yr PV Cost Shifts (2025–2060)", fontsize=10, fontweight="bold")
    ax.set_xlabel("PV delta (billion USD$_{2024}$, 4.5% PV)")
    ax.tick_params(axis="y", labelsize=7.2)
    ax.grid(axis="x", ls="--")

    fig.tight_layout()
    fig.savefig(OUT / "Summary_Fig2_Economics_and_Bridge.png")
    plt.close(fig)


def plot_fig3_summary():
    df3a = pd.read_csv(DATA / "Fig3a_Thermochemical_Carbon_and_Efficiency.csv")
    df3b = pd.read_csv(DATA / "Fig3b_2060_Standardized_LCOF_Supply_Curves.csv")

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=300)

    ax = axes[0]
    y = np.arange(len(df3a))
    ax.barh(y, df3a["ch4_carbon_share_pct"], color=COL_BIO, label="CH$_4$ product carbon")
    ax.barh(y, df3a["ccs_carbon_share_pct"], left=df3a["ch4_carbon_share_pct"], color=COL_NO, label="Captured CO$_2$ (CCS)")
    ax.barh(y, df3a["vent_carbon_share_pct"],
            left=df3a["ch4_carbon_share_pct"] + df3a["ccs_carbon_share_pct"], color="#94A3B8", label="Uncaptured vent")
    ax.set_yticks(y)
    ax.set_yticklabels(df3a["pathway"], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Feedstock carbon fate (%)")
    ax.set_title("Fig. 3a: Stoichiometric Carbon Partitioning", fontsize=10, fontweight="bold")
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")

    ax = axes[1]
    for cname, col in [("Bio-SNG+CCS", COL_NO), ("Bio e-SNG", COL_BIO), ("DAC e-SNG", COL_DAC)]:
        sub = df3b[df3b["curve"].str.contains(cname.split()[0], case=False, na=False)].copy()
        if sub.empty:
            continue
        sub = sub.sort_values("standardized_LCOF_USD_MWh")
        cum_q = sub["q_TWh"].cumsum()
        ax.step(cum_q, sub["standardized_LCOF_USD_MWh"], where="pre", lw=1.8, color=col, label=cname)
    ax.set_title("Fig. 3b: 2060 Standardized LCOF Supply Curves", fontsize=10, fontweight="bold")
    ax.set_xlabel("Cumulative 2060 supply (TWh yr$^{-1}$)")
    ax.set_ylabel("Standardized LCOF (USD MWh$^{-1}$)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8)

    fig.tight_layout()
    fig.savefig(OUT / "Summary_Fig3_Thermodynamics_LCOF.png")
    plt.close(fig)


def plot_fig4_fig5_summary():
    df4 = pd.read_csv(DATA / "Fig4_2060_Multi_Carrier_Balances.csv")
    df5b = pd.read_csv(DATA / "Fig5e_2060_Active_Basins_Sequestration.csv")

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), dpi=300)

    ax = axes[0]
    x = np.arange(len(df4))
    w = 0.32
    ax.bar(x - w / 2, df4["co2_sink_basin_storage_Mt"], width=w, color="#8C6D46", label="Basin storage")
    ax.bar(x + w / 2, df4["co2_sink_bio_esng_Mt"] + df4["co2_sink_dac_esng_Mt"], width=w, color=COL_BIO, label="Sabatier e-SNG")
    ax.set_xticks(x)
    ax.set_xticklabels(df4["scenario"], fontsize=9)
    ax.set_ylabel("2060 captured CO$_2$ allocation (Mt yr$^{-1}$)")
    ax.set_title("Fig. 4c: 2060 Captured CO$_2$ Sink Allocation", fontsize=10, fontweight="bold")
    ax.grid(axis="y", ls="--")
    ax.legend(frameon=False, fontsize=8)

    ax = axes[1]
    y = np.arange(len(df5b))
    ax.barh(y - 0.18, df5b["stored_eSNG_DAC_Mt"], height=0.35, color=COL_DAC, alpha=0.85, label="eSNG-DAC")
    ax.barh(y + 0.18, df5b["stored_eSNG_Bio_Mt"], height=0.35, color=COL_BIO, alpha=0.90, label="eSNG-Bio")
    ax.set_yticks(y)
    ax.set_yticklabels(df5b["basin"], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("2060 annual sequestration (Mt CO$_2$ yr$^{-1}$)")
    ax.set_title("Fig. 5e: 14 Active Sedimentary Basins", fontsize=10, fontweight="bold")
    ax.grid(axis="x", ls="--")
    ax.legend(frameon=False, fontsize=8)

    fig.tight_layout()
    fig.savefig(OUT / "Summary_Fig4_Fig5_Balances_and_Basins.png")
    plt.close(fig)


def plot_fig6_fig7_summary():
    df6e = pd.read_csv(DATA / "Fig6e_2060_Hourly_Price_Bin_Activity_Shares.csv")
    df7 = pd.read_csv(DATA / "Fig7ae_TableS9_Paired_FourStage_Sensitivities.csv")
    df7f = pd.read_csv(DATA / "Fig7f_Biogenic_CO2_Gathering_Fee_Screening.csv")

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.1), dpi=300)

    ax = axes[0]
    x = np.arange(len(df6e))
    w = 0.25
    ax.bar(x - w, df6e["dac_esng_in_eSNG_DAC_pct"], width=w, color=COL_DAC, label="DAC e-SNG")
    ax.bar(x, df6e["bio_esng_in_eSNG_Bio_pct"], width=w, color=COL_BIO, label="Biogenic e-SNG")
    ax.bar(x + w, df6e["basin_co2_storage_in_eSNG_Bio_pct"], width=w, color="#8C6D46", label="Basin CO$_2$ storage")
    ax.set_xticks(x)
    ax.set_xticklabels(df6e["nodal_power_price_bin_USD_MWh"], fontsize=8)
    ax.set_ylabel("Share of annual activity (%)")
    ax.set_xlabel("Hourly power price bin (USD MWh$^{-1}$)")
    ax.set_title("Fig. 6e: Operating Regimes by Power Price", fontsize=9.8, fontweight="bold")
    ax.grid(axis="y", ls="--")
    ax.legend(frameon=False, fontsize=7.5)

    ax = axes[1]
    savings = -df7["delta_pv_Bio_minus_DAC_BUSD"]
    ax.bar(df7["sensitivity_group"], savings, color=COL_BIO, alpha=0.88)
    ax.set_ylabel("35-yr PV saving (billion USD$_{2024}$)")
    ax.set_title("Fig. 7b: 7-Group 35-yr PV Savings (2025–2060)", fontsize=9.8, fontweight="bold")
    ax.tick_params(axis="x", rotation=32, labelsize=7.5)
    ax.grid(axis="y", ls="--")

    ax = axes[2]
    ax.plot(df7f["biogenic_co2_gathering_fee_USD_t"], df7f["baseline_35yr_pv_retained_saving_BUSD"],
            marker="o", lw=1.8, color=COL_BIO, label="Baseline 35-yr PV (fixed flow)")
    ax.plot(df7f["biogenic_co2_gathering_fee_USD_t"], df7f["case_S1_fixed_flow_35yr_pv_saving_BUSD"],
            marker="s", lw=1.6, ls="--", color=COL_DAC, label="Case S1 35-yr PV (fixed flow)")
    ax.scatter([15], [0.30], color=COL_NO, s=48, zorder=5, label="C1_Feed LP re-opt (+0.30 B)")
    ax.axhline(0, color="#334155", lw=0.8)
    ax.set_xlabel("Biogenic CO$_2$ gathering fee (USD t$^{-1}$)")
    ax.set_ylabel("Net PV saving (billion USD$_{2024}$)")
    ax.set_title("Fig. 7f: Gathering-Fee Break-Even Screening", fontsize=9.8, fontweight="bold")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=7.2)

    fig.tight_layout()
    fig.savefig(OUT / "Summary_Fig6_Fig7_Dispatch_and_Sensitivities.png")
    plt.close(fig)


if __name__ == "__main__":
    plot_fig2_summary()
    plot_fig3_summary()
    plot_fig4_fig5_summary()
    plot_fig6_fig7_summary()
    print(f"Successfully generated 4 summary verification figures in {OUT}")
