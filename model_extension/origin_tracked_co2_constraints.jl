# ==============================================================================
# Origin-Tracked Shared-Capacity CO2 Network Accounting Module (Reference Code)
# ==============================================================================
# Paper: "Biogenic CO2 Reshapes Synthetic Methane Pathways in Net-Zero China"
# Target Journal: Engineering (Chinese Academy of Engineering / Elsevier)
#
# Upstream Capacity-Expansion Framework:
#   MacroEnergy.jl v0.3.0 (https://github.com/macroenergy/MacroEnergy.jl)
#
# Purpose:
#   Standalone JuMP/Julia algebraic reference implementation of Equations (4)-(6)
#   in the main text and Supplementary Equations (S4)-(S10) in Supplementary Note S1:
#     1. Origin-segregated CO2 conservation (c in {:DAC, :bio, :fos}) at every node
#        z and representative hour t, enforcing zero inter-origin mixing.
#     2. Single-built, single-billed shared physical transport pipeline (Eq. 5 / S6)
#        and geological injection complex (Eq. S7) capacity envelopes summed across
#        all three origins, preventing infrastructure double-counting.
#     3. Policy eligibility valves:
#          - No-eSNG:  u_DAC == 0, u_bio == 0, u_fos == 0
#          - eSNG-DAC: u_DAC >= 0, u_bio == 0, u_fos == 0
#          - eSNG-Bio: u_DAC >= 0, u_bio >= 0, u_fos == 0
#     4. Origin-neutral net-zero emissions constraint (Eq. 6 / S10) ensuring zero
#        double-counting when biogenic CO2 is diverted from sequestration to e-SNG.
#
# Note:
#   This file provides the clean algebraic formulation without proprietary
#   provincial hourly demand, renewable, or infrastructure input tables.
# ==============================================================================

using JuMP

const CO2_ORIGINS = (:DAC, :bio, :fos)

"""
    add_origin_tracked_co2_constraints!(
        model::Model;
        zones,
        hours,
        weights::Dict,
        pipes,          # vector of named tuples: (id, from, to, loss)
        injectors,      # vector of named tuples: (id, zone, basin)
        basins,         # vector of basin ids
        basin_cap::Dict,
        regime::Symbol = :eSNG_Bio,
        q_cap,          # Dict[(c, z, t)] -> JuMP expression/variable for captured CO2 (t/h)
        d_esng,         # Dict[(z, t)]    -> JuMP expression/variable for total e-SNG CO2 intake (t/h)
        K_pipe,         # Dict[pipe_id]   -> shared physical CO2 pipeline capacity variable (t/h)
        K_inj,          # Dict[inj_id]    -> shared physical CO2 injector capacity variable (t/h)
    )

Embeds the origin-segregated CO2 balance, single-billed shared physical capacity
envelopes, and policy-eligibility intake valves into a MacroEnergy.jl / JuMP model.
"""
function add_origin_tracked_co2_constraints!(
    model::Model;
    zones,
    hours,
    weights::Dict,
    pipes,
    injectors,
    basins,
    basin_cap::Dict,
    regime::Symbol = :eSNG_Bio,
    q_cap,
    d_esng,
    K_pipe,
    K_inj,
)
    @assert regime in (:No_eSNG, :eSNG_DAC, :eSNG_Bio) "Unknown regime: $regime"

    pipe_ids = [p.id for p in pipes]
    inj_ids  = [j.id for j in injectors]

    # Origin-tagged hourly pipeline flow, geological injection, and Sabatier intake (t CO2 / h)
    @variable(model, f_co2[c in CO2_ORIGINS, l in pipe_ids, t in hours] >= 0)
    @variable(model, i_co2[c in CO2_ORIGINS, j in inj_ids,  t in hours] >= 0)
    @variable(model, u_co2[c in CO2_ORIGINS, z in zones,    t in hours] >= 0)

    # 1. Policy carbon-feedstock eligibility valves (strict fossil prohibition: u_fos == 0)
    for z in zones, t in hours
        fix(u_co2[:fos, z, t], 0.0; force = true)
        if regime == :No_eSNG
            fix(u_co2[:DAC, z, t], 0.0; force = true)
            fix(u_co2[:bio, z, t], 0.0; force = true)
        elseif regime == :eSNG_DAC
            fix(u_co2[:bio, z, t], 0.0; force = true)
        end
    end

    # 2. Sabatier methanation total CO2 intake aggregation (Eq. S9)
    @constraint(model, esng_co2_intake[z in zones, t in hours],
        sum(u_co2[c, z, t] for c in CO2_ORIGINS) == d_esng[(z, t)]
    )

    # 3. Origin-segregated nodal CO2 conservation (Eq. 4 / Eq. S4)
    in_pipes  = Dict(z => [p for p in pipes if p.to == z]   for z in zones)
    out_pipes = Dict(z => [p for p in pipes if p.from == z] for z in zones)
    zone_injs = Dict(z => [j.id for j in injectors if j.zone == z] for z in zones)

    @constraint(model, co2_origin_balance[c in CO2_ORIGINS, z in zones, t in hours],
        q_cap[(c, z, t)]
        + sum((1.0 - p.loss) * f_co2[c, p.id, t] for p in in_pipes[z])
        - sum(f_co2[c, p.id, t] for p in out_pipes[z])
        - sum(i_co2[c, j, t] for j in zone_injs[z])
        - u_co2[c, z, t]
        == 0.0
    )

    # 4. Single-built, single-billed shared physical CO2 pipeline envelope (Eq. 5 / Eq. S6)
    @constraint(model, shared_co2_pipe_cap[l in pipe_ids, t in hours],
        sum(f_co2[c, l, t] for c in CO2_ORIGINS) <= K_pipe[l]
    )

    # 5. Single-built, single-billed shared geological injector envelope (Eq. S7)
    @constraint(model, shared_co2_inj_cap[j in inj_ids, t in hours],
        sum(i_co2[c, j, t] for c in CO2_ORIGINS) <= K_inj[j]
    )

    # 6. Annual geological basin sequestration ceiling (Eq. S8)
    basin_injs = Dict(b => [j.id for j in injectors if j.basin == b] for b in basins)
    @constraint(model, basin_annual_ceiling[b in basins],
        sum(weights[t] * sum(i_co2[c, j, t] for c in CO2_ORIGINS, j in basin_injs[b]) for t in hours)
        <= basin_cap[b]
    )

    return (f_co2 = f_co2, i_co2 = i_co2, u_co2 = u_co2)
end

"""
    add_net_co2_cap_constraint!(
        model::Model;
        hours,
        weights::Dict,
        E_fos_stack,    # Dict[t] -> fossil stack & process CO2 emissions (t/h)
        M_comb_ch4,     # Dict[t] -> terminal delivered CH4 energy (MWh_LHV/h)
        E_vent_bio,     # Dict[t] -> uncaptured biogenic process vent (t/h)
        B_dry_draw,     # Dict[t] -> dry-biomass harvest (t_dry/h)
        Q_dac_cap,      # Dict[t] -> atmospheric DAC capture (t/h)
        E_cap_annual::Float64 = 0.0,
        eps_ch4::Float64 = 0.202,      # t CO2 / MWh_CH4 (IPCC 56.1 t/TJ, calibrated to Sabatier intake)
        mu_bio::Float64  = -1.800,     # t CO2-eq / t_dry photosynthetic uptake
    )

Enforces the system-wide net CO2 emission cap (Eq. 6 / Eq. S10), yielding the dual
shadow price pi_CO2 (USD / t CO2). Diverting 1.000 t of biogenic CO2 from permanent
sequestration to e-SNG cancels identically against terminal CH4 oxidation, leaving the
foregone sequestration opportunity cost (+pi_CO2) endogenously priced without double-counting.
"""
function add_net_co2_cap_constraint!(
    model::Model;
    hours,
    weights::Dict,
    E_fos_stack,
    M_comb_ch4,
    E_vent_bio,
    B_dry_draw,
    Q_dac_cap,
    E_cap_annual::Float64 = 0.0,
    eps_ch4::Float64 = 0.202,
    mu_bio::Float64  = -1.800,
)
    @constraint(model, net_co2_cap,
        sum(weights[t] * (
            E_fos_stack[t]
            + eps_ch4 * M_comb_ch4[t]
            + E_vent_bio[t]
            + mu_bio * B_dry_draw[t]
            - Q_dac_cap[t]
        ) for t in hours)
        <= E_cap_annual
    )
    return net_co2_cap
end
