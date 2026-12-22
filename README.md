# Biogenic CO₂ Reshapes Synthetic Methane Pathways in Net-Zero China

[![License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-lightgrey.svg)](LICENSE)

Public source data, standalone origin-tracked CO₂ network constraint code, and reproducible plotting scripts accompanying the research article:

> **Biogenic CO₂ Reshapes Synthetic Methane Pathways in Net-Zero China**
> Xiwang Xiang, Hongxi Luo, Anna Li, Ershun Du\*, Haiyang Jiang, Tianduo Peng, Zixuan Qiao, Eric Larson, Luca Bonaldo, and Qin Wang
> *Submitted to Engineering (Chinese Academy of Engineering / Elsevier, Special Issue: ST-NECD)*

---

## Overview

Electrolytic synthetic natural gas (`e-SNG`) provides drop-in methane for chemical feedstocks and pure-CH₄ industrial loads beyond direct hydrogen-blending limits, yet its conversion efficiency, levelized cost, and system value depend critically on carbon-feedstock boundaries.

This study extends the open-source multi-sector capacity-expansion framework [**MacroEnergy.jl (v0.3.0)**](https://github.com/macroenergy/MacroEnergy.jl) with an **origin-differentiated, shared-capacity CO₂ accounting module** tracking atmospheric direct air capture (`DAC`), biogenic (`bio`), and fossil (`fos`) CO₂ streams across China's 31 mainland provinces over a **35-year transition horizon from the 2025 base year to 2060** (`2025–2060`, across four sequential milestone stages: `2026–2030 [2030]`, `2031–2040 [2040]`, `2041–2050 [2050]`, and `2051–2060 [2060]`, discounted to end-2025 at `4.5% yr⁻¹` in constant `USD₂₀₂₄`).

### Key Quantitative Findings (`eSNG-Bio` vs. `eSNG-DAC`, 2060 & 2025–2060 PV)
- **Route divergence at invariant demand**: Combined 2060 synthetic methane stays near `1,334.3–1,370.9 TWh yr⁻¹`, but permitting biogenic CO₂ (with `0.0000 Mt` fossil CO₂ entering methanation) expands 2060 `e-SNG` **14.5-fold** (`32.8 → 475.3 TWh yr⁻¹`, `96.01 Mt CO₂`), displacing `−424.0 TWh yr⁻¹` of `Bio-SNG+CCS` and `−73.3 TWh yr⁻¹` (`−16.5%`: `CA→XJ −66.3`, `RU→HLJ −7.0 TWh yr⁻¹`) of overland pipeline imports.
- **Thermodynamic & cost advantage**: Coupling Sabatier methanation with separated biogenic CO₂ raises biomass carbon-to-CH₄ yield **2.84×** (`32.8% → 93.3%`), avoids DAC's **48%** standardized cost premium (`86.4` vs. `58.3 USD MWh⁻¹` nationally; `71.5` vs. `48.0 USD MWh⁻¹` in renewable hubs), and captures **99.0%** (`−17.77 B USD` PV; `−3.36 USD t⁻¹` CO₂ shadow price) of achievable `e-SNG` system savings.
- **Infrastructure & grid relief**: Cuts dry-biomass harvest (`−7.9%`), permanent sequestration (`−15.1%`, `−141.9 Mt yr⁻¹`), coal-CCS (`−100%`), CO₂ pipeline freight turnover (`−24.7%`), and LP-weighted VRE curtailment (`−390.3 TWh yr⁻¹`, `5.4% → 3.3%`), while nearly doubling seasonal underground gas storage cycling (`180` vs. `96 TWh`).
- **Provenance & robustness**: Hourly audits confirm `≥33.8%` of `e-SNG` carbon exceeds synchronous local `Bio-SNG+CCS`, and all seven four-stage paired sensitivities (`16` trajectories, `64` globally optimal stages) yield positive PV savings (`+0.30` to `+19.73 B USD`).

---

## Repository Structure

```text
Biogenic-CO2-eSNG-China/
├── README.md
├── LICENSE
├── requirements.txt
├── model_extension/
│   └── origin_tracked_co2_constraints.jl          # Standalone JuMP/Julia module (Eqs. 4-6 & S4-S10)
├── source_data/
│   ├── Table1_2060_Core_TEA_Parameters.csv        # 2060 core technology TEA & carbon parameters
│   ├── Table3_2060_Provincial_CO2_Provenance_Audit.csv  # 31-province hourly provenance & archetype summary
│   ├── Fig2ac_Decadal_Gas_Supply_and_CO2_Prices.csv     # 2030-2060 gas trajectories & CO2 shadow prices
│   ├── Fig2b_2060_Gas_Balance_Bridge.csv          # 2060 two-zone gas substitution bridge (Δ=0)
│   ├── Fig2d_TableS5_35yr_Subsector_Cost_Decomposition.csv  # 2025-2060 14-subsector PV & undiscounted costs
│   ├── Fig3a_Thermochemical_Carbon_and_Efficiency.csv   # Carbon-atom fate & specific energy inputs
│   ├── Fig3b_2060_Standardized_LCOF_Supply_Curves.csv   # 31-province standardized 2060 LCOF supply curves
│   ├── Fig3c_Decadal_LCOF_and_Import_Parity.csv   # 2030-2060 LCOF learning vs. LNG/pipe import parity
│   ├── Fig4_2060_Multi_Carrier_Balances.csv       # 2060 national biomass, CO2, and H2 balances
│   ├── Fig5d_2060_Top12_CO2_Corridors.csv         # Top 7 interprovincial & top 5 province-to-basin corridors
│   ├── Fig5e_2060_Active_Basins_Sequestration.csv # 14 active onshore/offshore sedimentary basins vs. ceilings
│   ├── Fig6c_2060_Monthly_Operating_Matrix.csv    # 12-month × 3-scenario operational summary matrix
│   ├── Fig6e_2060_Hourly_Price_Bin_Activity_Shares.csv  # Activity-weighted nodal electricity-price bins
│   ├── Fig7ae_TableS9_Paired_FourStage_Sensitivities.csv # All 7 paired four-stage sensitivity groups
│   └── Fig7f_Biogenic_CO2_Gathering_Fee_Screening.csv   # 0-20 USD/t gathering-fee screening & C1_Feed
└── plotting_scripts/
    └── reproduce_summary_figures.py               # Portable script reproducing summary plots from source_data/
```

---

## Upstream Optimization Engine & Data Scope

- **Core Optimization Engine**: All multi-stage national optimizations are built on open-source [**MacroEnergy.jl (v0.3.0)**](https://github.com/macroenergy/MacroEnergy.jl) (Julia / JuMP).
- **Three-Origin CO₂ Extension**: `model_extension/origin_tracked_co2_constraints.jl` provides the clean, self-contained JuMP algebraic implementation of the origin-segregated CO₂ balance, single-built/single-billed shared pipeline and injection envelopes, policy intake valves (`u_fos ≡ 0`), and net-zero carbon cap documented in Supplementary Note S1.
- **Aggregated Source Data Scope**: To respect third-party licensing and regional infrastructure confidentiality, this repository archives aggregated, publication-grade source data supporting Figures 2–7 and Tables 1–3 and S4–S9 rather than raw 31-province hourly weather/load/network input databases.

---

## Quickstart: Reproduce Verification Figures

```bash
pip install -r requirements.txt
python plotting_scripts/reproduce_summary_figures.py
```

Generated summary charts are written to `output_figures/`.

---

## Citation

If you use the source data or origin-tracked CO₂ network constraints from this repository, please cite:

```bibtex
@article{xiang2026biogenic_esng,
  author  = {Xiang, Xiwang and Luo, Hongxi and Li, Anna and Du, Ershun and Jiang, Haiyang and Peng, Tianduo and Qiao, Zixuan and Larson, Eric and Bonaldo, Luca and Wang, Qin},
  title   = {Biogenic {CO$_2$} reshapes synthetic methane pathways in net-zero {China}},
  journal = {Engineering},
  year    = {2026},
  note    = {Submitted}
}
```
