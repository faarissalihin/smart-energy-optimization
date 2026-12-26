# Smart Energy Optimization System for Office Building
## Mathematical Optimization Model — V1.0

**Document:** `docs/04-optimization-model.md`  
**Version:** 1.0  
**Status:** V1 mathematical specification approved for implementation, incorporating approved Phase 05 decisions (MR-01, MR-02) and subsequent approved decisions; physical engineering assumptions (including D-08 topology and R-07 inverter-limit/tolerance) remain unverified and deferred
**System version:** V1  
**Optimization method:** Mixed-Integer Linear Programming (MILP)  
**Implementation:** Python + Pyomo  
**Supported solver:** HiGHS (V1; GLPK not supported)  
**Decision log:** `docs/decision-log.md` — MR-01 electrical balance correction and MR-02 Solar Surplus Charging approved by project owner on 2026-12-24; common AC bus remains a temporary assumption requiring engineering verification

---

## 1. Purpose

This document defines the mathematical optimization model for Version 1 (V1) of the Smart Energy Optimization System for Office Building.

The model determines how an office building should use available solar photovoltaic (PV) energy, charge and discharge its Battery Energy Storage System (BESS), and import electricity from the utility grid.

The primary objective is to minimize electricity operating cost while maintaining a feasible electrical energy balance and respecting equipment operating constraints.

This document is the mathematical source of truth for the V1 optimization engine.

The implementation must follow the equations and assumptions documented here. Any proposed change to the mathematical model must be documented and reviewed before implementation.

## 2. V1 Scope

### 2.1 Included components

- Solar PV generation.
- Battery Energy Storage System (BESS).
- Utility grid electricity import.
- Building electrical demand.
- PV curtailment.
- Electricity tariff.
- Battery charging and discharging constraints.
- Battery state-of-charge (SOC) tracking.
- Grid import limit.

### 2.2 Excluded components

The following components are outside V1 scope:

- Combined Heat and Power (CHP).
- Thermal energy generation and consumption.
- Boilers and thermal storage.
- Electricity export to the grid.
- AI-based load forecasting.
- AI-based solar forecasting.
- Real-time control and automatic equipment actuation.
- Demand response and participation in electricity markets.
- Multi-building optimization.

These may be considered in future versions.

### 2.3 V1 operating assumptions

| Item | V1 assumption |
|---|---|
| Optimization horizon | 24 hours |
| Time interval | 1 hour |
| Number of intervals | 24 |
| Solar operation | Self-consumption |
| Battery charging source | Solar PV surplus only — PV serves building load first; no grid charging in V1 (see §8.3) |
| Grid operation | Import only |
| Grid export | Disabled |
| CHP | Excluded |
| Thermal load | Excluded |
| Forecasting | Supplied input data |
| Optimization | Deterministic |
| Battery simultaneous charging/discharging | Not allowed |

V1 is an offline or scheduled optimization model using supplied hourly input data. It is not yet a real-time building energy management controller.

## 3. Modeling Boundary and Units

All electrical power variables in the optimization model are measured at the building's common AC electrical bus, unless explicitly stated otherwise.

This boundary is important because PV generation, battery charging/discharging and building load must be compared on a consistent electrical basis.

**Temporary modeling assumption:** The common AC bus and the associated power variables are a temporary mathematical modeling assumption recorded in `docs/decision-log.md` (INV-07). They are not a verified physical topology. Inverter constraints in §8.9 and §8.10 must remain inactive unless verified topology and equipment specifications are provided.

| Quantity | Symbol | Unit |
|---|---|---|
| Building load | \(L_t\) | kW |
| Available PV power | \(PV^{avail}_t\) | kW |
| PV supplied to building | \(P^{PV,load}_t\) | kW |
| PV supplied to battery | \(P^{PV,charge}_t\) | kW |
| PV curtailed | \(P^{PV,curt}_t\) | kW |
| Grid import | \(P^{grid}_t\) | kW |
| Battery charging power | \(P^{charge}_t\) | kW |
| Battery discharging power | \(P^{discharge}_t\) | kW |
| Battery stored energy | \(SOC_t\) | kWh |
| Electricity tariff | \(C^{grid}_t\) | RM/kWh |
| Battery degradation cost | \(C^{deg}\) | RM/kWh AC-side throughput |
| Time interval | \(\Delta t\) | hour |

**Important:** `PV_available_kw` represents available PV output at the defined AC-side modeling boundary. It is not automatically equivalent to installed PV nameplate capacity in kWp.

If source data represents DC-side PV output, the conversion efficiency and inverter boundary must be defined before using the data in this model.

## 4. Sets and Indices

Let:

\[
T = \{1,2,\ldots,24\}
\]

where \(t\) represents each hourly optimization interval.

The time interval is:

\[
\Delta t = 1 \text{ hour}
\]

The implementation should not hard-code the assumption that every future dataset must contain exactly 24 records. However, V1 daily optimization must validate that the selected dataset represents the intended 24-hour horizon.

## 5. Input Parameters

### 5.1 Building and PV parameters

| Parameter | Symbol | Description |
|---|---|---|
| Building load | \(L_t\) | Building electrical demand during interval \(t\) |
| Available PV power | \(PV^{avail}_t\) | Available solar power at the AC modeling boundary |
| Maximum PV inverter output | \(P^{PV,max}\) | Optional PV inverter limit, if applicable |
| Maximum grid import | \(P^{grid,max}\) | Maximum permitted grid import |

### 5.2 Battery parameters

| Parameter | Symbol | Description |
|---|---|---|
| Battery capacity | \(E^{max}\) | Nominal battery energy capacity (denominator for SOC% reporting) |
| Minimum SOC | \(E^{min}\) | Minimum permitted stored energy |
| Maximum SOC | \(E^{upper}\) | Maximum permitted stored energy |
| Initial SOC | \(E^0\) | Stored energy before the first interval |
| Maximum charging power | \(P^{charge,max}\) | Maximum battery charging power |
| Maximum discharging power | \(P^{discharge,max}\) | Maximum battery discharging power |
| Charging efficiency | \(\eta_c\) | Battery charging efficiency |
| Discharging efficiency | \(\eta_d\) | Battery discharging efficiency |

SOC is represented as stored energy in kWh, not as a percentage.

SOC percentage may be calculated for reporting:

\[
SOC\%_t = \frac{SOC_t}{E^{max}}\times100
\]

\(E^{max}\) is the nominal battery capacity used as the SOC% reporting denominator; it is not the upper operating SOC limit. The permitted operating range is \(E^{min}\leq SOC_t\leq E^{upper}\), and \(E^{upper}\) may be less than \(E^{max}\). The SOC% formula is retained as documented (INV-09).

### 5.3 Cost parameters

| Parameter | Symbol | Description |
|---|---|---|
| Grid electricity tariff | \(C^{grid}_t\) | Electricity cost per kWh |
| Battery degradation cost | \(C^{deg}\) | Cost per kWh of AC-side battery throughput |

The V1 tariff input represents an energy-based electricity charge only.

Demand charges, fixed charges, taxes, other tariff adjustments and time-of-use tariff structures must be modeled separately when their actual billing rules and data are available.

The degradation cost must be configurable. The current formula applies \(C^{deg}\) to AC-side battery throughput \(P^{charge}_t + P^{discharge}_t\) (INV-08). A value of zero may be used for an initial technical test only; it must not be interpreted as evidence that battery cycling has no cost, and a non-zero value requires later engineering validation.

## 6. Decision Variables

All power variables are non-negative.

| Variable | Type | Description |
|---|---|---|
| \(P^{PV,load}_t\) | Continuous | PV power allocated directly to building load |
| \(P^{PV,charge}_t\) | Continuous | PV power allocated to battery charging |
| \(P^{PV,curt}_t\) | Continuous | Available PV power that is curtailed |
| \(P^{grid}_t\) | Continuous | Grid electricity imported |
| \(P^{charge}_t\) | Continuous | Battery charging power |
| \(P^{discharge}_t\) | Continuous | Battery discharging power |
| \(SOC_t\) | Continuous | Battery stored energy at the end of interval \(t\) |
| \(y_t\) | Binary | Battery operating mode |

Battery operating mode:

- \(y_t=1\): charging mode.
- \(y_t=0\): discharging or idle mode.

## 7. Objective Function

### 7.1 Primary objective: Minimize operating cost

The primary objective is to minimize total grid electricity cost and estimated battery degradation cost.

\[
\min Z =
\sum_{t\in T}
\Delta t
\left[
C^{grid}_t P^{grid}_t
+
C^{deg}
\left(
P^{charge}_t+P^{discharge}_t
\right)
\right]
\]

Where:

- \(C^{grid}_t P^{grid}_t\) represents grid electricity cost during interval \(t\).
- \(C^{deg}(P^{charge}_t+P^{discharge}_t)\) represents the modeled battery throughput cost.
- \(\Delta t\) converts power in kW into energy in kWh.

### 7.2 Solar self-consumption priority

The model must not export solar energy to the grid.

The PV allocation equation in Section 8.1 ensures that available PV is either:

1. Used directly by the building.
2. Allocated to battery charging.
3. Curtailed.

Under the approved Solar Surplus Charging policy (§8.3), PV first serves the building load; only PV surplus remaining after serving building demand may be allocated to battery charging.

Minimizing operating cost generally encourages the use of available PV when the grid tariff is positive.

However, cost minimization alone does not guarantee maximum PV self-consumption in every possible tariff or parameter configuration.

Therefore, the implementation should use a two-stage optimization procedure:

**Stage 1 — Cost optimization**

Find the minimum achievable primary objective \(Z^*\).

**Stage 2 — PV curtailment minimization**

Minimize:

\[
\min Z_2 =
\sum_{t\in T}P^{PV,curt}_t\Delta t
\]

subject to all original constraints and the additional condition:

\[
Z \leq Z^*+\epsilon
\]

Here, \(\epsilon\) is the documented two-stage objective tolerance in **RM** (`stage2_objective_tolerance_rm` in the proposed configuration schema) used to account for solver precision. It must be configured explicitly; no numeric value is fixed by this specification. If `stage2_objective_tolerance_rm` is not set, Stage 2 must not be run and unresolved configuration must be reported; no hidden default may substitute for ε. It is separate from the validation residual tolerance \(\tau\) in **kW** (§12) and from any solver-specific feasibility tolerance (INV-04). For the owner-approved Phase 09 solver-tolerance semantics, `solver_feasibility_tolerance: null` means no explicit solver tolerance option is set and HiGHS defaults apply; exact numeric mapping, when configured, is documented in `docs/solver-configuration.md` and is never interchanged with ε or τ.

This second stage minimizes PV curtailment among solutions that are effectively optimal in primary operating cost.

The implementation must report both the primary operating cost and total curtailed PV energy.

## 8. Mathematical Constraints

### 8.1 PV allocation constraint

Available PV power must be allocated between direct building consumption, battery charging and curtailment.

\[
P^{PV,load}_t+
P^{PV,charge}_t+
P^{PV,curt}_t
=
PV^{avail}_t
\]

All three variables must be non-negative.

This equation prevents the model from using more PV power than is available.

### 8.2 Electrical energy balance

All terms are measured at the common AC modeling boundary. PV-to-battery power is included on the supply side together with PV-to-load, grid import and battery discharge:

\[
P^{PV,load}_t+
P^{PV,charge}_t+
P^{grid}_t+
P^{discharge}_t
=
L_t+
P^{charge}_t
\]

This corrected balance was approved by the project owner on 2026-12-24 (MR-01) and replaces the earlier equation that omitted \(P^{PV,charge}_t\).

With the Solar Surplus Charging equality \(P^{charge}_t = P^{PV,charge}_t\) (§8.3), the electrical balance simplifies to:

\[
P^{PV,load}_t+
P^{grid}_t+
P^{discharge}_t
=
L_t
\]

This equation ensures that electricity supplied equals electricity consumed at the defined common AC modeling boundary.

### 8.3 Solar surplus battery charging

V1 uses **Solar Surplus Charging**, approved by the project owner on 2026-12-24 (MR-02 / D-07). PV must serve building load first; only PV surplus remaining after serving building load may charge the battery; grid charging is not permitted in V1. This is a mathematical operating policy on the common AC modeling boundary, not a verified physical charging topology.

Define derived input parameters from the exogenous interval inputs \(L_t\) and \(PV^{avail}_t\):

\[
PV^{load,min}_t = \min\left(L_t, PV^{avail}_t\right)
\]

\[
PV^{surplus,max}_t = \max\left(0, PV^{avail}_t - L_t\right)
\]

These are constants computed per interval from input data; the constraints below remain linear.

PV serves building load first:

\[
P^{PV,load}_t = PV^{load,min}_t
\]

PV power allocated to battery charging is limited to PV surplus:

\[
0 \le P^{PV,charge}_t \le PV^{surplus,max}_t
\]

Solar charging equality:

\[
P^{charge}_t=P^{PV,charge}_t
\]

Together with the PV allocation balance (§8.1), electrical balance (§8.2) and non-negativity:

- When \(PV^{avail}_t \geq L_t\), \(P^{PV,load}_t = L_t\), and grid import and battery discharge are forced to zero; usable PV surplus may charge the battery or be curtailed.
- When \(PV^{avail}_t < L_t\), \(P^{PV,charge}_t = P^{charge}_t = 0\), and grid import and/or battery discharge supply the remaining building load.
- Actual battery charging may be lower than the maximum feasible value \(\min(PV^{surplus,max}_t, P^{charge,max})\) depending on the objective, degradation cost, SOC/terminal SOC limits, battery-disabled state and Stage 2 tolerance \(\epsilon\). Any surplus not charged is curtailed via §8.1.

Solar Allocation Charging was evaluated during Phase 05 (`docs/mathematical-model-review.md` §8) and was not selected because it allowed grid import to serve building load while PV was allocated to battery charging. This formulation assumes all power variables are measured at the common AC-side modeling boundary; if actual equipment uses DC-coupled or hybrid topology, conversion path and losses must be reviewed before using actual data.

### 8.4 Battery state-of-charge equation

Battery stored energy changes according to charging and discharging activity.

\[
SOC_t =
SOC_{t-1}
+
\eta_c P^{charge}_t\Delta t
-
\frac{P^{discharge}_t\Delta t}{\eta_d}
\]

For the first interval:

\[
SOC_1 =
E^0
+
\eta_c P^{charge}_1\Delta t
-
\frac{P^{discharge}_1\Delta t}{\eta_d}
\]

For subsequent intervals:

\[
SOC_t =
SOC_{t-1}
+
\eta_c P^{charge}_t\Delta t
-
\frac{P^{discharge}_t\Delta t}{\eta_d},
\quad t=2,\ldots,24
\]

The equation accounts for charging and discharging efficiency.

### 8.5 Battery SOC limits

\[
E^{min}\leq SOC_t\leq E^{upper}
\]

The following configuration relationship must also hold:

\[
0\leq E^{min}\leq E^{upper}\leq E^{max}
\]

The initial SOC must satisfy:

\[
E^{min}\leq E^0\leq E^{upper}
\]

\(E^{upper}\) is the upper operating SOC limit; \(E^{max}\) is the nominal battery capacity used as the SOC% reporting denominator and may be greater than \(E^{upper}\) (§5.2).

### 8.6 Maximum battery charging power

\[
0\leq P^{charge}_t
\leq P^{charge,max}y_t
\]

When \(y_t=0\), charging is disabled.

### 8.7 Maximum battery discharging power

\[
0\leq P^{discharge}_t
\leq P^{discharge,max}(1-y_t)
\]

When \(y_t=1\), discharging is disabled.

Together, these two constraints prevent simultaneous battery charging and discharging.

### 8.8 Grid import limit

\[
0\leq P^{grid}_t\leq P^{grid,max}
\]

This constraint limits electricity imported from the utility grid.

If the grid limit is insufficient to supply building demand under the available PV and battery conditions, the model may become infeasible.

The V1 model must report infeasibility clearly. It must not silently discard building demand.

### 8.9 PV inverter limit — topology-dependent

A PV inverter limit may be applied as:

\[
P^{PV,load}_t+P^{PV,charge}_t
\leq P^{PV,max}
\]

This constraint is appropriate only if the defined variables pass through the same relevant PV inverter boundary.

Do not apply this equation blindly to every installation.

If PV and battery use separate inverters, or a shared hybrid inverter, the actual topology and equipment ratings must determine the correct constraints.

Until the topology is specified, this constraint should be optional and disabled unless the configuration explicitly provides a justified limit. The current common AC bus is a temporary mathematical assumption (INV-07); do not activate this constraint without verified topology and equipment specifications.

### 8.10 Battery inverter limit — topology-dependent

If battery charging and discharging share an inverter with a defined AC-side power rating, the relevant limits may be:

\[
P^{charge}_t\leq P^{BESS,charge,max}
\]

\[
P^{discharge}_t\leq P^{BESS,discharge,max}
\]

These limits may be represented by the battery maximum charging and discharging parameters already defined.

If the installation has additional shared inverter constraints, those must be modeled according to the equipment topology. Do not activate battery inverter constraints without verified topology and equipment specifications (INV-07).

### 8.11 Terminal SOC policy

The model must define the required battery energy at the end of the optimization horizon.

Three policies are supported conceptually:

**Policy A — Cyclic SOC**

\[
SOC_{24}=E^0
\]

This is suitable for a repeated daily simulation where the battery should end the day at its initial energy level.

**Policy B — Minimum terminal SOC**

\[
SOC_{24}\geq E^{terminal,min}
\]

This is suitable when the battery must retain a specified minimum energy reserve.

**Policy C — Target terminal SOC**

\[
SOC_{24}=E^{terminal,target}
\]

This is suitable when a specific final battery energy level is required.

The selected policy must be configured explicitly.

Provisional configuration schema (`docs/decision-log.md`, INV-03):

- `simulation.terminal_soc_policy`: `cyclic`, `minimum`, or `target`.
- `cyclic`: no terminal SOC value is required; `terminal_soc_minimum_kwh` and `terminal_soc_target_kwh` must not be supplied as non-null values.
- `minimum`: `simulation.terminal_soc_minimum_kwh` is required and must satisfy \(E^{min}\leq E^{terminal,min}\leq E^{upper}\).
- `target`: `simulation.terminal_soc_target_kwh` is required and must satisfy \(E^{min}\leq E^{terminal,target}\leq E^{upper}\).
- Missing, unknown, non-finite or contradictory terminal SOC configuration must be rejected. No engineering values are pre-set; values are supplied by configuration.

Do not assume that cyclic SOC is always appropriate. It may cause infeasibility if the available PV energy and building load cannot support the required terminal SOC. Under Solar Surplus Charging, a cyclic or target terminal SOC may also become infeasible if the battery is required to discharge during PV-deficit intervals and later PV surplus is insufficient to restore stored energy, including efficiency losses; this is an operating-policy consequence, not necessarily a formula error.

For initial daily simulation, cyclic SOC is recommended as the baseline policy, subject to feasibility testing.

### 8.12 Battery disabled behavior

When `battery.enabled: false` (provisional decision, `docs/decision-log.md` INV-05):

- Battery flows are fixed to zero:
  \[
  P^{charge}_t = 0,\qquad P^{discharge}_t = 0,\qquad P^{PV,charge}_t = 0
  \]
- The battery operating mode is inactive (\(y_t = 0\), or the variable/constraints are omitted consistently in implementation).
- Battery SOC constraints and the terminal SOC battery constraint are not applied.
- PV allocation and Solar Surplus rules still apply: \(P^{PV,load}_t = PV^{load,min}_t\) and excess PV is curtailed; grid import supplies any remaining building deficit within the grid limit.
- Reported `battery_soc_kwh` and `battery_soc_percent` are `null` (not fabricated values). Reports, exports and dashboard must not interpret `null` as SOC zero or present a disabled battery as a battery with 0% SOC.
- Enabled-battery equations in §8.4–§8.11 are unchanged.

---

## 9. Model Feasibility and Error Handling

The optimization engine must distinguish between:

- Optimal solution found.
- Feasible solution found but not proven optimal.
- Infeasible model.
- Unbounded model.
- Solver error.
- Invalid input data.

The application must not present an infeasible or failed optimization as a valid result.

The engine must preserve solver status and termination condition in its output.

No artificial load shedding should be introduced in V1 without explicit approval and a separately documented penalty and interpretation.

## 10. Illustrative Configuration

The following values are for software development and synthetic testing only.

They are not verified specifications for any actual office building.

| Parameter | Illustrative value |
|---|---:|
| Solar PV installed capacity | 100 kWp |
| Battery nominal capacity | 150 kWh |
| Battery minimum energy | 15 kWh |
| Battery maximum energy | 135 kWh |
| Initial battery energy | 75 kWh |
| Maximum charging power | 50 kW |
| Maximum discharging power | 50 kW |
| Charging efficiency | 0.95 |
| Discharging efficiency | 0.95 |
| Grid import limit | 1,000 kW |
| Time interval | 1 hour |
| Optimization horizon | 24 hours |
| Grid export | Disabled |
| Battery degradation cost | 0 RM/kWh for initial technical tests |

The PV available-power profile must be supplied separately as hourly data.

Installed PV capacity in kWp must not be substituted directly for hourly available output in kW.

The illustrative battery degradation cost of 0 RM/kWh is for initial technical tests only and is not evidence that cycling has no cost (INV-08).

## 11. Required Optimization Outputs

The engine should produce the following outputs for every interval:

- Timestamp.
- Building load (kW).
- Available PV power (kW).
- PV supplied to building (kW).
- PV supplied to battery (kW).
- Curtailed PV power (kW).
- Grid import (kW).
- Battery charging power (kW).
- Battery discharging power (kW).
- Battery SOC (kWh).
- Battery SOC (%).
- Grid electricity cost (RM).
- Battery degradation cost (RM), if enabled.

When `battery.enabled: false`, battery SOC (kWh) and SOC (%) are reported as `null` per §8.12 and must not be interpreted as zero or 0% SOC.

Daily summary outputs should include:

- Total building energy demand (kWh).
- Total available PV energy (kWh).
- Total PV energy used directly by the building (kWh).
- Total PV energy used for battery charging (kWh).
- Total PV curtailment (kWh).
- Total grid electricity imported (kWh).
- Total battery discharge energy (kWh).
- Total grid electricity cost (RM).
- Total estimated battery degradation cost (RM).
- Total modeled operating cost (RM).
- Initial and final SOC.
- Solver status.
- Solver termination condition.
- Optimization runtime.

## 12. Model Validation Requirements

Before the optimization engine is considered complete, the following tests must be performed.

In this section, \(\tau\) denotes the documented absolute validation tolerance in **kW** for power/energy-balance and PV-allocation residuals (`validation_residual_tolerance_kw` in the proposed configuration schema). If `validation_residual_tolerance_kw` is not set, residual validation must not be reported as passed; it must be reported as incomplete/not validated and no hidden default may be substituted. \(\tau\) is separate from the two-stage objective tolerance \(\epsilon\) in **RM** (§7.2) and from solver-specific feasibility tolerances, whose unit and semantics are defined by the solver and must not be interchanged with \(\epsilon\) or \(\tau\). No numeric value is fixed by this specification (INV-04). Solver `solver_feasibility_tolerance: null` leaves HiGHS tolerance options unset (HiGHS defaults apply); numeric solver tolerance mapping is documented separately in `docs/solver-configuration.md`.

### 12.1 Energy balance validation

For every interval:

\[
\left|
P^{PV,load}_t+
P^{PV,charge}_t+
P^{grid}_t+
P^{discharge}_t-
L_t-
P^{charge}_t
\right|
\leq \tau
\]

where \(\tau\) is the documented absolute validation tolerance in kW. This is the approved MR-01 balance.

### 12.2 PV allocation validation

For every interval:

\[
\left|
P^{PV,load}_t+
P^{PV,charge}_t+
P^{PV,curt}_t-
PV^{avail}_t
\right|
\leq \tau
\]

For Solar Surplus Charging, also verify for every interval:

- \(P^{PV,load}_t = \min(L_t, PV^{avail}_t)\)
- \(P^{charge}_t = P^{PV,charge}_t\)
- \(0 \le P^{PV,charge}_t \le \max(0, PV^{avail}_t - L_t)\)
- When \(PV^{avail}_t \geq L_t\), grid import and battery discharge are zero.

### 12.3 Battery SOC validation

Check that:

- SOC never falls below the minimum.
- SOC never exceeds the maximum.
- SOC follows the charging/discharging equation.
- Charging and discharging never occur simultaneously.
- Terminal SOC follows the selected policy.

### 12.4 Grid validation

Check that:

- Grid import is non-negative.
- Grid import does not exceed the configured maximum.
- Grid export does not occur.

### 12.5 Cost validation

Independently recalculate grid cost and degradation cost from the resulting dispatch data.

Compare the independently calculated values with the optimization objective.

### 12.6 Scenario tests

At minimum, test:

1. No solar generation.
2. Solar generation exceeds building load.
3. Solar generation is insufficient for building load.
4. Battery initially at minimum SOC.
5. Battery initially at maximum SOC.
6. Battery charging power limit reached.
7. Battery discharging power limit reached.
8. Grid import limit reached.
9. Zero battery capacity or disabled battery, if supported.
10. Terminal SOC infeasibility.
11. Invalid input data.
12. Solver failure or unavailable solver.

## 13. V2 Extension: CHP and Thermal Optimization

CHP is intentionally excluded from V1.

A future V2 model may include:

- CHP electrical output.
- CHP thermal output.
- CHP fuel consumption.
- CHP operating efficiency.
- CHP minimum and maximum operating limits.
- CHP ON/OFF binary variable.
- CHP startup and shutdown constraints, if required.
- Building thermal demand.
- Boiler operation.
- Thermal storage, if justified.

The relationship between CHP electrical and thermal output must be based on the selected equipment's performance characteristics.

Do not assume a universal fixed electrical-to-thermal output ratio.

CHP should only be considered when a meaningful and consistent thermal demand exists.

## 14. Implementation Mapping

Suggested Python variable names:

| Mathematical symbol | Python variable name |
|---|---|
| \(L_t\) | `building_load_kw` |
| \(PV^{avail}_t\) | `pv_available_kw` |
| \(P^{PV,load}_t\) | `pv_to_load_kw` |
| \(P^{PV,charge}_t\) | `pv_to_battery_kw` |
| \(P^{PV,curt}_t\) | `pv_curtailed_kw` |
| \(P^{grid}_t\) | `grid_import_kw` |
| \(P^{charge}_t\) | `battery_charge_kw` |
| \(P^{discharge}_t\) | `battery_discharge_kw` |
| \(SOC_t\) | `battery_soc_kwh` |
| \(y_t\) | `battery_mode` |

The mathematical model should be implemented in a dedicated optimization module.

Do not place all mathematical equations, data loading, validation and reporting logic in a single Python file.

## 15. Engineering Decisions Requiring Review

The following decisions must be resolved before using the model with actual building data:

1. Confirm whether PV input data is measured at the DC or AC boundary.
2. Confirm the PV and battery inverter topology.
3. Confirm whether battery power ratings are AC-side or DC-side.
4. Confirm actual usable battery capacity and SOC limits.
5. Confirm battery efficiency data and whether efficiency varies with operating conditions.
6. Confirm the applicable electricity tariff and billing components.
7. Confirm the actual grid import limit.
8. Select the terminal SOC policy for each simulation use case.
9. Determine whether demand charges should be included.
10. Determine whether the 24-hour horizon is sufficient for the intended operational analysis.

The AI agent must not invent values for unresolved engineering decisions.

MR-01 electrical balance correction and MR-02 Solar Surplus Charging policy were approved by the project owner on 2026-12-24 and incorporated in this document. The common AC bus remains a temporary mathematical assumption requiring engineering verification. Open provisional and pending decisions are recorded in `docs/decision-log.md`.

## 16. Final V1 Definition

V1 is a deterministic, hourly MILP optimization model for an office building using:

- Solar PV.
- Battery energy storage.
- Grid electricity import.
- Building electrical demand.

Its purpose is to evaluate an economically sensible dispatch strategy under explicitly defined equipment and tariff assumptions.

The model must prioritize mathematical correctness, energy balance, traceability and reproducibility over visual presentation or claims of financial savings.

