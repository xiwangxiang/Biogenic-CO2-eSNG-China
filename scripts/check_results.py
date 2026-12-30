"""Check national balances and compare the 2060 scenarios."""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "source_data"
NO, DAC, BIO = "No-eSNG", "eSNG-DAC", "eSNG-Bio"
BASE, LOW, LIMITED, FEE = "baseline", "low_cost_DAC", "biomass_minus_30pct", "bio_fee_15_USD_per_t"


def read(name, keys):
    rows = {}
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = tuple(row.pop(k) for k in keys)
            values = {k: float(v) for k, v in row.items()}
            if key in rows or not all(math.isfinite(v) and v >= 0 for v in values.values()):
                raise ValueError(f"Duplicate key or invalid value in {name}: {key}")
            rows[key] = values
    return rows


def total(r):
    return r["esng_TWh"] + r["biosng_ccs_TWh"] + r["biosng_unabated_TWh"]


def check_transport(carbon):
    print("\n2060 CO2 transport (Table S4C). Change = 100 * (eSNG-Bio / eSNG-DAC - 1)")
    print(f"{'Metric':34} {'Links':>5} {NO:>10} {DAC:>10} {BIO:>10} {'Change':>9}")
    for field, label in [
        ("throughput_{}_MtCO2", "Segment throughput (Mt/yr)"),
        ("estimated_flow_{}_Gt_km", "Est. distance-weighted (Gt km/yr)"),
    ]:
        for (scenario,), row in carbon.items():
            if not 0 < row[field.format(122)] <= row[field.format(134)]:
                raise ValueError(f"Inconsistent network totals for {scenario}: {label}")
        for n in (122, 134):
            a, d, b = (carbon[(s,)][field.format(n)] for s in (NO, DAC, BIO))
            change = 100 * (b / d - 1)
            print(f"{label:34} {n:5} {a:10.2f} {d:10.2f} {b:10.2f} {change:+8.2f}%")


def main():
    results = read("national.csv", ("case", "scenario"))
    carbon = read("carbon_2060.csv", ("scenario",))
    expected = {(BASE, NO), (FEE, BIO)}
    expected.update((c, s) for c in (BASE, LOW, LIMITED) for s in (DAC, BIO))
    if results.keys() != expected or carbon.keys() != {(NO,), (DAC,), (BIO,)}:
        raise ValueError("Unexpected case or missing scenario")
    for (case, scenario), r in results.items():
        feed = r["dac_feed_MtCO2"] + r["bio_feed_MtCO2"]
        if (scenario != BIO and r["bio_feed_MtCO2"] > 0) or (scenario == NO and feed > 0):
            raise ValueError(f"Ineligible feed in {case}, {scenario}")
        if abs(feed - 0.202 * r["esng_TWh"]) > 0.0002:
            raise ValueError(f"CO2 balance failed in {case}, {scenario}")

    print("2060 change in TWh/yr (eSNG-Bio minus eSNG-DAC); savings in billion 2024 USD")
    print(f"{'Case':24} {'e-SNG':>8} {'Synthetic CH4':>15} {'Gas imports':>13} {'PV savings':>12}")
    for case in (BASE, LOW, LIMITED, FEE):
        d = results[BASE if case == FEE else case, DAC]
        b = results[case, BIO]
        savings = d["pv_billion_USD2024"] - b["pv_billion_USD2024"]
        print(f"{case:24} {b['esng_TWh'] - d['esng_TWh']:>+8.1f} {total(b) - total(d):>+15.1f} "
              f"{b['gas_imports_TWh'] - d['gas_imports_TWh']:>+13.1f} {savings:>12.2f}")

    b = carbon[(BIO,)]
    feed = results[BASE, BIO]["bio_feed_MtCO2"]
    lower = b["annual_gasifier_deficit_MtCO2"] + b["hourly_mismatch_MtCO2"]
    if lower > feed or feed > b["biogenic_capture_MtCO2"]:
        raise ValueError("Inconsistent biogenic CO2 bounds")
    print(f"Baseline biogenic capture used in methanation: {100 * feed / b['biogenic_capture_MtCO2']:.1f}%")
    print(f"Biogenic feed exceeding same-hour local gasifier capture: at least {100 * lower / feed:.1f}%")
    low = results[LOW, BIO]
    share = low["bio_feed_MtCO2"] / (low["bio_feed_MtCO2"] + low["dac_feed_MtCO2"])
    print(f"Biogenic share of methanation CO2 with low-cost DAC: {100 * share:.1f}%")
    check_transport(carbon)


if __name__ == "__main__":
    main()
