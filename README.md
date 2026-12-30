# Biogenic CO₂ and synthetic methane in China

No-eSNG disables CO₂ methanation. eSNG-DAC allows CO₂ from direct air capture only. eSNG-Bio also allows biogenic CO₂. All three exclude fossil CO₂ as a feedstock.

- [National results](source_data/national.csv) cover 2060 annual flows and 2026–2060 system costs in billions of 2024 USD, discounted to end-2025 at 4.5% per year. The biogenic CO₂ fee comparison reuses baseline eSNG-DAC.
- [Baseline carbon flows in 2060](source_data/carbon_2060.csv) include capture, storage and transport. Annual provincial deficits plus hourly mismatches give a lower bound on biogenic CO₂ demand beyond same-province, same-hour BioSNG+CCS capture.

Figure 5d covers **122 shared pipelines** (54 interprovincial trunklines and 68 basin feeders). Table S4C also reports **134 links**, including 12 inter-basin relays for annual storage allocation. Throughput (Mt CO₂/yr) counts each tonne once per segment traversed. Estimated distance-weighted flow (Gt CO₂·km/yr) sums segment flows weighted by 1.15 times the great-circle distance between representative endpoints.

Run `python scripts/check_results.py` with Python 3.9+ to check the comparisons. The [JuMP example](model_extension/origin_tracked_co2_constraints.jl) illustrates origin tracking and shared capacity.
