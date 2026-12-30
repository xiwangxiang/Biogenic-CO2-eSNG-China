# One-hour illustration of CO2 balances, eligibility and shared capacity.
# Each origin travels from a capture node to a conversion node. Residual
# CO2 goes through one feeder to one injector. All rates are in t CO2/h.
# No time aggregation, basin transfers, investment decisions or emissions cap.
using JuMP

function carbon_example(scenario; availability=1.0)
    permitted = Dict("No-eSNG" => (), "eSNG-DAC" => (:air,),
                     "eSNG-Bio" => (:air, :bio))
    haskey(permitted, scenario) || throw(ArgumentError("unknown scenario"))
    0 <= availability <= 1 || throw(ArgumentError("invalid availability"))
    origins = (:air, :bio, :fossil)
    # Illustrative upper bounds, unrelated to the national results.
    supply = Dict(:air => 2.0, :bio => 4.0, :fossil => 3.0)
    m = Model()
    @variable(m, 0 <= capture[c in origins] <= supply[c])
    @variable(m, flow[origins] >= 0)
    @variable(m, feed[origins] >= 0)
    @variable(m, injection[origins] >= 0)
    @variable(m, methane >= 0)  # MWh (LHV) per hour

    for c in origins
        if !(c in permitted[scenario])
            fix(feed[c], 0.0; force=true)
        end
        @constraint(m, capture[c] == flow[c])
        @constraint(m, flow[c] == feed[c] + injection[c])
    end
    @constraint(m, sum(feed) == 0.202 * methane)
    @constraint(m, trunk, sum(flow) <= 7.0 * availability)
    # Feeder flow equals injection and leaves the conversion node only once.
    @constraint(m, feeder, sum(injection) <= 5.0 * availability)
    @constraint(m, well, sum(injection) <= 4.0 * availability)
    return m
end

if abspath(PROGRAM_FILE) == @__FILE__
    print(carbon_example("eSNG-Bio"))
end
