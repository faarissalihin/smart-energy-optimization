# Phase 05 — Solar Surplus Charging Mathematical Proposal

**Document:** `docs/phase-05-solar-surplus-charging-proposal.md`  
**Phase:** 05 — Mathematical Model Review and Validation  
**Status:** Approved by project owner on 2026-12-24 (MR-02) — incorporated into `docs/04-optimization-model.md`  
**Date:** 2026-12-24  
**Related documents:** `docs/04-optimization-model.md`, `docs/mathematical-model-review.md`, `docs/phase-05-owner-decision-brief.md`, `docs/architecture/system-architecture.md`, `docs/decision-log.md`

> **Status of this proposal:** Project owner approved **Solar Surplus Charging** for V1 on 2026-12-24 (MR-02 / D-07), and approved the MR-01 electrical balance correction. This formulation has been incorporated into `docs/04-optimization-model.md` §8.3 and §12.2. The common AC modeling boundary remains a temporary assumption requiring engineering validation; no code, configuration or dataset has been implemented.

---

## 1. Purpose and Plain-Language Definition

**Solar Surplus Charging** means:

1. Solar PV serves the building electrical load first.
2. Only PV power left over after serving the building load may be used to charge the battery.
3. If there is no PV surplus (PV is less than or equal to the building load), battery charging is zero.
4. If PV surplus exceeds the battery charging limit or available battery capacity, the excess PV is curtailed.
5. Grid import may supply any remaining building load after PV and battery discharge, but grid import is never used to charge the battery in V1.

This is a **model-level operating policy**, not a verified physical wiring or inverter topology. Physical AC/DC boundaries and inverter arrangements remain subject to engineering verification (D-08/INV-07).

---

## 2. Variables and Parameters

### 2.1 Existing model parameters

| Symbol | Plain meaning | Unit |
|---|---|---|
| $L_t$ | Building electrical load in interval $t$ | kW |
| $PV^{avail}_t$ | Available PV power in interval $t$ | kW |
| $P^{charge,max}$ | Maximum battery charging power | kW |
| $P^{discharge,max}$ | Maximum battery discharging power | kW |
| $P^{grid,max}$ | Maximum allowed grid import | kW |
| $E^{min}, E^{upper}, E^{max}$ | Minimum operating SOC, upper operating SOC and nominal battery capacity | kWh |
| $E^0$ | Initial battery stored energy | kWh |
| $\eta_c, \eta_d$ | Battery charging and discharging efficiency | fraction |
| $\Delta t$ | Duration of each interval | hour |
| $C^{grid}_t$ | Energy tariff in interval $t$ | RM/kWh |
| $C^{deg}$ | Battery degradation cost per AC-side throughput | RM/kWh |

### 2.2 Existing model decision variables

| Symbol | Plain meaning | Unit/type |
|---|---|---|
| $P^{PV,load}_t$ | PV power supplied directly to the building | kW |
| $P^{PV,charge}_t$ | PV power allocated to battery charging | kW |
| $P^{PV,curt}_t$ | PV power curtailed (not used) | kW |
| $P^{grid}_t$ | Grid electricity imported | kW |
| $P^{charge}_t$ | Battery charging power | kW |
| $P^{discharge}_t$ | Battery discharging power | kW |
| $SOC_t$ | Battery stored energy at the end of interval $t$ | kWh |
| $y_t$ | Battery mode binary: 1 = charging mode, 0 = discharging/idle mode | binary |

### 2.3 Derived input parameters for Solar Surplus Charging

The following values are calculated directly from the two input data series $L_t$ and $PV^{avail}_t$. They are **parameters, not decision variables**, so they do not add new binary variables or nonlinear solver terms:

$$
PV^{load,min}_t = \min\left(L_t, PV^{avail}_t\right)
$$

This is the maximum PV power that the building can use in interval $t$: the smaller of building load and available PV.

$$
PV^{surplus,max}_t = \max\left(0, PV^{avail}_t - L_t\right)
$$

This is the PV power left over after the building load is served: zero when PV is insufficient, and the difference when PV exceeds load.

---

## 3. Complete Mathematical Formulation for Solar Surplus Charging

The core model equations for PV allocation, electrical balance, SOC, power limits, grid limits and objectives otherwise remain as documented in `docs/04-optimization-model.md`. The Solar Surplus policy replaces the charging allocation rule with the following constraints.

**Common AC modeling boundary assumption:** All power quantities below are measured at the common AC modeling boundary described in `docs/04-optimization-model.md` §3. This is a temporary mathematical modeling assumption, not a verified physical topology; `pv_available_kw`, PV-to-building, PV-to-battery, grid import, battery charge/discharge and building load are compared on the same AC-side accounting basis. Inverter arrangement, DC/AC conversion losses, meter locations and efficiency scope remain unverified (D-08/INV-07). Power variables are non-negative unless stated otherwise, and grid export is disabled.

### S-01 — PV serves building load first

$$
P^{PV,load}_t = PV^{load,min}_t = \min\left(L_t, PV^{avail}_t\right)
$$

**Meaning:** PV is always used for the building first. If PV is less than load, all PV serves the building; if PV exceeds load, exactly the building load is served by PV. The building cannot be served by grid while PV is available and being curtailed or sent to the battery. When $PV^{avail}_t \ge L_t$, S-01 fixes $P^{PV,load}_t = L_t$; together with S-04, S-05 and non-negativity of grid import and battery discharge, this forces both grid import and battery discharge to be zero in that interval (see §7.1).

### S-02 — PV allocation balance

$$
P^{PV,load}_t + P^{PV,charge}_t + P^{PV,curt}_t = PV^{avail}_t
$$

All PV allocation variables are non-negative:

$$
P^{PV,load}_t \ge 0,\qquad P^{PV,charge}_t \ge 0,\qquad P^{PV,curt}_t \ge 0
$$

**Meaning:** Every unit of available PV must be either used by the building, allocated to battery charging from surplus, or curtailed.

### S-03 — Charging limited to PV surplus

$$
0 \le P^{PV,charge}_t \le PV^{surplus,max}_t
$$

**Meaning:** PV power allocated to battery charging cannot exceed the PV remaining after serving the building. When $PV^{avail}_t \leq L_t$, $PV^{surplus,max}_t = 0$, so no battery charging from PV is allowed. Combined with S-04 and S-07, the maximum feasible charging power is bounded by $\min(PV^{surplus,max}_t, P^{charge,max})$, and may be further limited by SOC or terminal SOC constraints; this is an upper bound, not a requirement that the solver charge at that value.

### S-04 — Solar charging equality

$$
P^{charge}_t = P^{PV,charge}_t
$$

**Meaning:** Battery charging power equals the PV power allocated to charging from surplus. Together with S-03, this ensures the battery charges only from PV surplus.

### S-05 — Electrical energy balance

**Dependency:** The MR-01 energy-balance correction was approved by the project owner on 2026-12-24. The equation below includes PV-to-battery power on the supply side:

$$
P^{PV,load}_t + P^{PV,charge}_t + P^{grid}_t + P^{discharge}_t
= L_t + P^{charge}_t
$$

With S-04 ($P^{charge}_t = P^{PV,charge}_t$) this simplifies to:

$$
P^{PV,load}_t + P^{grid}_t + P^{discharge}_t = L_t
$$

**Meaning:** All terms are measured at the common AC modeling boundary, all power variables are non-negative, and the PV-to-battery flow is included on the supply side. After accounting for the PV-to-battery flow, the remaining electrical supply (PV to building, grid import and battery discharge) must equal the building load. This is the same correction recommended in MR-01; without it, the energy balance remains inconsistent when battery charging is nonzero. S-05 is applied together with S-01 and S-04, not in isolation.

### S-06 — Battery SOC dynamics and limits (unchanged)

For interval $t=1$:

$$
SOC_1 = E^0 + \eta_c P^{charge}_1 \Delta t - \frac{P^{discharge}_1 \Delta t}{\eta_d}
$$

For subsequent intervals $t=2,\ldots,24$:

$$
SOC_t = SOC_{t-1} + \eta_c P^{charge}_t \Delta t - \frac{P^{discharge}_t \Delta t}{\eta_d}
$$

$$
E^{min} \leq SOC_t \leq E^{upper}
$$

$$
E^{min} \leq E^0 \leq E^{upper}
$$

**Meaning:** Only PV surplus charging power $P^{charge}_t$ increases stored energy, subject to charging efficiency; battery discharge decreases stored energy subject to discharging efficiency. The same SOC limits and initial SOC condition apply.

### S-07 — Charging and discharging power limits and exclusivity (unchanged)

$$
0 \leq P^{charge}_t \leq P^{charge,max} y_t
$$

$$
0 \leq P^{discharge}_t \leq P^{discharge,max} (1 - y_t)
$$

$$
y_t \in \{0,1\}
$$

**Meaning:** Charging cannot exceed the maximum charge power and is disabled when $y_t=0$; discharging is disabled when $y_t=1$. The battery cannot charge and discharge simultaneously.

### S-08 — Grid import limits and no export (unchanged)

$$
0 \leq P^{grid}_t \leq P^{grid,max}
$$

**Meaning:** Grid import is non-negative and bounded by the configured limit. There is no grid export variable; PV not used by the building or battery is curtailed.

### S-09 — Terminal SOC policies (unchanged)

$$
\begin{aligned}
\text{cyclic:}\quad & SOC_{24} = E^0 \\
\text{minimum:}\quad & SOC_{24} \geq E^{terminal,min} \\
\text{target:}\quad & SOC_{24} = E^{terminal,target}
\end{aligned}
$$

The selected policy applies when the battery is enabled. If a target or minimum is unreachable under the Solar Surplus policy, the model must report infeasibility rather than relax the policy. **Terminal SOC consequence:** under Solar Surplus, battery charging is restricted to PV surplus, so a terminal SOC condition such as cyclic SOC can become infeasible if the battery is required to discharge during PV-deficit intervals and later PV surplus is insufficient to restore the energy, including charging/discharging efficiency losses. This is an intended consequence of the operating policy and the configured scenario, not necessarily a formula error; see the example in §5.3.

### S-10 — Battery disabled behavior

When `battery.enabled: false`:

$$
P^{charge}_t = 0,\qquad P^{discharge}_t = 0,\qquad P^{PV,charge}_t = 0
$$

- The battery operating mode is inactive ($y_t = 0$, or removed consistently by the implementation).
- Battery SOC constraints and terminal SOC constraints are not applied.
- Reported SOC and SOC% are `null` (not zero).
- PV allocation and balance still apply: $P^{PV,load}_t = PV^{load,min}_t$, and any excess PV is curtailed.

**Meaning:** A disabled battery cannot charge or discharge. PV still serves the building first, remaining surplus is curtailed, and grid import supplies any remaining building deficit.

### S-11 — Objective functions (unchanged)

The primary objective remains:

$$
\min Z = \sum_{t \in T} \Delta t \left[ C^{grid}_t P^{grid}_t + C^{deg} \left( P^{charge}_t + P^{discharge}_t \right) \right]
$$

The second stage remains PV curtailment minimization subject to preserving the primary optimum within the configured $\epsilon$ tolerance:

$$
\min Z_2 = \sum_{t \in T} P^{PV,curt}_t \Delta t
\quad \text{subject to} \quad
Z \leq Z^* + \epsilon
$$

**Meaning:** The Solar Surplus policy changes the feasible charging region, not the cost objective or the two-stage curtailment objective. Stage 2 minimizes PV curtailment **subject to** the Stage 1 optimum $Z^*$ and the configured tolerance $\epsilon$ ($Z \leq Z^* + \epsilon$); it is not an unconstrained instruction to use all surplus PV for battery charging. Stage 2 must not run when $\epsilon$ is unset. Excess PV may still be curtailed, and actual battery charging may be lower than the maximum feasible value, because of the configured maximum charging power, SOC upper limit, terminal SOC policy, battery-disabled state, charge/discharge exclusivity, degradation cost, primary objective trade-offs and the allowed primary-cost tolerance $\epsilon$.

---

## 4. Example 1 — Maximum Feasible Charging Under Stated Assumptions (PV 100 kW, Load 70 kW, Max Charging 50 kW)

**Maximum feasible charging is an upper bound, not a guaranteed solver decision.** The quantity $\min(PV^{surplus,max}_t, P^{charge,max})$ is the maximum charging power allowed by the Solar Surplus and power-limit constraints. The solver may choose a lower charging value depending on the objective function, degradation cost, SOC upper limit, terminal SOC policy, battery-disabled state, tariff conditions and the Stage 2 tolerance $\epsilon$; any PV not charged is curtailed under S-02.

Assumptions for this example: one 1-hour interval, battery is enabled with available SOC room, no battery discharge, no binding terminal SOC constraint, and no other losses beyond the defined model efficiencies.

| Step | Calculation | Result |
|---|---|---|
| PV used by building | $P^{PV,load} = \min(100, 70)$ | **70 kW** |
| PV surplus after load | $P^{PV,surplus} = \max(0, 100 - 70)$ | **30 kW** |
| Maximum feasible charging power | Limited by surplus 30 kW and max charge 50 kW: $\min(30, 50)$ | **Up to 30 kW** |
| PV curtailed at maximum feasible charging | $100 - 70 - 30$ | **0 kW** |
| Grid import | Load fully supplied by PV: $70 - 70$ | **0 kW** |

Battery energy increase over the hour **if the solver chooses the maximum feasible charging value**:

$$
\Delta SOC = \eta_c \times 30\ \text{kW} \times 1\ \text{h} = 30\eta_c\ \text{kWh}
$$

No numerical value for $\eta_c$ is assumed here. If the solver chooses less than 30 kW (for example, due to degradation cost, terminal SOC policy or objective trade-off), the stored-energy increase is smaller and the uncharged PV surplus is curtailed.

---

## 5. Additional Examples

### 5.1 Example 2 — PV is insufficient for the building load (maximum feasible charging forced to zero)

Given: $PV^{avail} = 40\ \text{kW}$, $L = 100\ \text{kW}$, $P^{charge,max} = 50\ \text{kW}$. Assume battery is not discharging and has no terminal constraint requiring discharge.

| Step | Calculation | Result |
|---|---|---|
| PV used by building | $\min(40, 100)$ | **40 kW** |
| PV surplus after load | $\max(0, 40 - 100)$ | **0 kW** |
| Maximum feasible charging power | Limited by surplus 0 kW and max 50 kW | **0 kW (forced)** |
| PV curtailed | $40 - 40 - 0$ | **0 kW** |
| Grid import required | Remaining load: $100 - 40$ (assuming no discharge) | **60 kW** |

If battery discharge were enabled, discharge could reduce the remaining 60 kW grid import subject to the SOC and discharge power limits; battery charging remains zero because there is no PV surplus. Since the upper bound is zero, the solver cannot choose any positive charging value in this interval.

### 5.2 Example 3 — PV surplus exceeds the battery charging limit (maximum feasible charging equals the limit)

Given: $PV^{avail} = 150\ \text{kW}$, $L = 70\ \text{kW}$, $P^{charge,max} = 50\ \text{kW}$. Assume battery has SOC room and no terminal constraint prevents charging.

| Step | Calculation | Result |
|---|---|---|
| PV used by building | $\min(150, 70)$ | **70 kW** |
| PV surplus after load | $\max(0, 150 - 70)$ | **80 kW** |
| Maximum feasible charging power | Limited by surplus 80 kW and max charge 50 kW: $\min(80, 50)$ | **Up to 50 kW** |
| PV curtailed at maximum feasible charging | $150 - 70 - 50$ | **30 kW** |
| Grid import | Load fully supplied by PV | **0 kW** |

**Meaning:** The maximum feasible charging power is 50 kW because of the battery power limit. The solver may choose less than 50 kW depending on objective, degradation cost, SOC or terminal SOC; if it chooses less, the curtailed PV increases above 30 kW because grid export is disabled.

### 5.3 Example 4 — Cyclic terminal SOC infeasible under Solar Surplus

This example shows that terminal SOC constraints can make a scenario infeasible under Solar Surplus without implying a formula error.

Assume a daily simulation with cyclic terminal SOC, $SOC_{24} = E^0$: the battery must finish at its starting energy level. Consider two intervals that dominate the daily battery energy balance; the other intervals have zero net battery energy change.

- **Interval 1 — PV deficit:** PV availability is 0 kW, building load is 100 kW and the configured grid import limit is 60 kW. To serve the remaining 40 kW, the battery must discharge at least 40 kW. This removes $40/\eta_d$ kWh of stored energy (for one hour).
- **Interval 2 — limited PV surplus:** PV availability is 90 kW and building load is 50 kW, giving 40 kW of PV surplus. Suppose maximum charging power is 40 kW. Charging at the maximum feasible 40 kW restores only $40\eta_c$ kWh of stored energy (for one hour).
- Because $\eta_c$ and $\eta_d$ are less than or equal to 1 (and in practice below 1), $40\eta_c \leq 40$ while $40/\eta_d \geq 40$; restoring the energy removed by discharge requires more than the discharged AC energy when losses exist. In addition, the battery may hit its upper SOC limit, or the surplus duration/charge limit may be insufficient.
- Therefore $SOC_{24}$ can remain below $E^0$, and the cyclic SOC constraint cannot be satisfied. The model must report **infeasible** rather than relax the terminal SOC constraint.

This is a consequence of the Solar Surplus operating policy (charging only from PV surplus) combined with the scenario data and terminal SOC policy. It does not mean the formula is wrong; it means the requested combination of load, grid limit, PV surplus, battery limits and terminal SOC is not feasible. A less restrictive terminal policy or adjusted scenario/configuration may be required.

---

## 6. Comparison With Solar Allocation Charging

### 6.1 Qualitative comparison

| Aspect | Solar Allocation Charging (not selected) | Solar Surplus Charging (approved 2026-12-24) |
|---|---|---|
| Charging rule | $P^{charge}_t = P^{PV,charge}_t$ with PV allocation; PV may be assigned to charging even while grid serves load | $P^{charge}_t = P^{PV,charge}_t$ and $P^{charge}_t \le \max(0, PV^{avail}_t - L_t)$; PV serves building first |
| PV priority | Not a hard building-first constraint; cost objective and Stage 2 encourage PV use | Building-first PV use is an explicit constraint |
| Grid import during charging | Feasible in general (accounting allows grid to serve load while PV charges battery) | Not feasible when PV surplus is charging the battery; grid import zero while PV covers building load |
| Tariff arbitrage risk | Possible under time-varying tariffs because grid can serve load while PV is allocated to charging | Avoids grid-backed charging via surplus restriction |
| Feasible flexibility | Broader; battery can charge from PV allocation even when PV < load | Narrower; charging only when PV > load |
| Terminal SOC feasibility | More flexible | Potentially more restrictive/infeasible under persistent PV surplus or low-surplus days |
| Curtailment behavior | Can curtail PV or allocate it to charging subject to constraints/objective | Excess beyond building load, charge limit and SOC room is curtailed |
| Model structure | Linear MILP with equality constraint | Remains linear MILP; $PV^{load,min}_t$ and $PV^{surplus,max}_t$ are precomputed input parameters |

### 6.2 Comparison using the same examples

| Scenario | Solar Surplus Charging (maximum feasible under stated assumptions) | Solar Allocation Charging (illustrative feasibility) |
|---|---|---|
| PV 100 kW, load 70 kW, max charge 50 kW | PV to load 70 kW; charge up to 30 kW; at full charging curtail 0 kW and grid 0 kW | Could charge up to 50 kW while PV to load falls to 50 kW and grid supplies 20 kW, depending on objective/configuration; feasible set allows grid import during charging |
| PV 40 kW, load 100 kW, max charge 50 kW | PV to load 40 kW; charge 0 kW (forced); curtail 0 kW; grid 60 kW (assuming no discharge) | Could allocate up to 40 kW PV to charging, PV to load 0 kW, battery charge 40 kW and grid 100 kW; this is the grid-backed charging behavior avoided by Solar Surplus |
| PV 150 kW, load 70 kW, max charge 50 kW | PV to load 70 kW; charge up to 50 kW; at full charging curtail 30 kW and grid 0 kW | Can also charge up to 50 kW and curtail 30 kW, but may alternatively serve less load from PV and import grid depending on objective; does not force building-first PV priority |

Solar Allocation results depend on objective weights, tariffs, degradation cost and terminal SOC constraints; the table shows what is **feasible** under each policy, not a claim that every feasible dispatch will be selected. For Solar Surplus Charging, the listed charging values are maximum feasible values under the stated assumptions; the solver may choose lower charging and correspondingly higher curtailment depending on objective, degradation cost, SOC and terminal SOC constraints.

---

## 7. Consistency Checks

### 7.1 Consistency with electrical energy balance

All quantities in this derivation are measured at the common AC modeling boundary described in §3. The derivation uses S-01, S-04, S-05 and non-negativity of grid import and battery discharge. It also relies on the MR-01 correction; the current E-02 without the PV-to-battery supply term is not consistent with this formulation.

**Case 1: $PV^{avail}_t \ge L_t$ (PV sufficient to cover the entire building load)**

- S-01 gives $P^{PV,load}_t = L_t$.
- S-04 gives $P^{charge}_t = P^{PV,charge}_t$.
- Corrected balance S-05 becomes:
  $L_t + P^{charge}_t + P^{grid}_t + P^{discharge}_t = L_t + P^{charge}_t$
- Therefore $P^{grid}_t + P^{discharge}_t = 0$. Since both variables are non-negative, **$P^{grid}_t = 0$ and $P^{discharge}_t = 0$**.
- This zero grid import and zero battery discharge is a direct consequence of S-01 (PV serving the full building load) combined with S-04, S-05 and non-negativity; it is not an extra assumption added independently.
- Battery charging is supplied only from the PV surplus under S-02/S-04; remaining surplus is curtailed via S-02. Actual charging may be below the maximum feasible value depending on objective, degradation cost, SOC/terminal SOC and Stage 2 tolerance.

**Case 2: $PV^{avail}_t < L_t$ (no PV surplus)**

- S-01 gives $P^{PV,load}_t = PV^{avail}_t$.
- S-02 gives $P^{PV,charge}_t = 0$ and $P^{PV,curt}_t = 0$, hence S-04 gives $P^{charge}_t = 0$.
- Corrected balance becomes:
  $PV^{avail}_t + P^{grid}_t + P^{discharge}_t = L_t$
- Grid import and battery discharge supply the remaining building load within their limits.

Thus energy is conserved in both cases. The proposal is consistent with the approved MR-01 correction; the earlier E-02 without that correction would remain inconsistent.

### 7.2 Consistency with battery SOC

- SOC changes only through $P^{charge}_t$ (positive term with $\eta_c$) and $P^{discharge}_t$ (negative term with $\eta_d$), unchanged from the original model.
- Under Solar Surplus, $P^{charge}_t = P^{PV,charge}_t \le PV^{surplus,max}_t$; charging never exceeds available PV surplus.
- SOC limits $E^{min} \le SOC_t \le E^{upper}$ and initial SOC condition remain enforced when the battery is enabled.
- Terminal SOC policies remain unchanged. If a terminal target cannot be met from available PV surplus, the model becomes infeasible and must report infeasibility rather than relax constraints.

### 7.3 Consistency with charge/discharge limits and exclusivity

- S-07 retains $0 \le P^{charge}_t \le P^{charge,max} y_t$ and $0 \le P^{discharge}_t \le P^{discharge,max}(1-y_t)$.
- When charging is positive, $y_t=1$ and discharge is zero.
- When PV surplus exists, S-01 forces building load to be served by PV, so the energy balance forces grid and discharge to zero; battery is either charging from surplus or idle (with surplus curtailed).
- When PV is insufficient, charging is zero by S-03/S-04, and discharge/grid may supply the deficit if $y_t=0$.

### 7.4 Consistency with grid limits and no export

- Grid import remains bounded by $P^{grid,max}$ and non-negative.
- No grid export variable exists; excess PV after building load, charging and SOC limits is curtailed.
- If the remaining load after PV and discharge exceeds $P^{grid,max}$, the model is infeasible; no load shedding is introduced.

### 7.5 Consistency with disabled battery behavior

When `battery.enabled: false`, S-10 fixes $P^{charge}_t = P^{discharge}_t = P^{PV,charge}_t = 0$:

- $P^{PV,load}_t = \min(L_t, PV^{avail}_t)$.
- $P^{PV,curt}_t = \max(0, PV^{avail}_t - L_t)$.
- Corrected balance gives $P^{grid}_t = \max(0, L_t - PV^{avail}_t)$ when within the grid limit.
- SOC and SOC% are reported as `null`; SOC constraints and terminal SOC constraints are not applied.
- No value is interpreted as SOC zero.

### 7.6 Linearity and model type

- $PV^{load,min}_t$ and $PV^{surplus,max}_t$ are computed from exogenous input parameters $L_t$ and $PV^{avail}_t$; they are constants per interval.
- Therefore S-01 through S-11 remain linear constraints (with the existing binary $y_t$ for battery mode). The model remains a MILP; no new binary variables and no nonlinear constraints are required.

---

## 8. Assumptions, Consequences and Items Requiring Engineering Validation

### 8.1 Assumptions in this proposal

1. **MR-01 correction approved 2026-12-24.** The formulation uses the approved corrected electrical balance with PV-to-battery supply included, now incorporated in `docs/04-optimization-model.md` §8.2; the earlier E-02 as written was not consistent with it.
2. **PV serves building load first.** This is the definition of Solar Surplus Charging. As a consequence, when $PV^{avail}_t \ge L_t$, battery discharging and grid import are forced to zero; a terminal SOC policy requiring battery discharge during persistent PV surplus may become infeasible. Likewise, if the battery discharges during a PV-deficit interval, later surplus may be insufficient to restore cyclic SOC due to efficiency losses and charging limits (see §5.3). This is a policy/scenario feasibility consequence, not necessarily a formula error.
3. **PV surplus is computed from input parameters before optimization:** $PV^{surplus,max}_t = \max(0, PV^{avail}_t - L_t)$. If the project intends a different definition of “surplus” (for example, accounting for mandatory battery discharge or other loads), that would be a separate policy definition requiring review.
4. **Battery is enabled in numeric examples:** Example charging values show the maximum feasible charging under stated assumptions, not a guaranteed solver decision. They assume the battery is enabled, has available SOC room and no binding terminal SOC constraint. If the battery is full, charging power is limited, degradation cost/objective discourages charging, or terminal SOC constraints bind, actual charging may be lower and more PV is curtailed.
5. **No equipment or physical topology is assumed.** Solar Surplus Charging is a mathematical policy on the common AC modeling boundary; it does not verify physical flow, inverter topology, meter locations or equipment ratings.
6. **No numeric efficiency or degradation value is assumed.** Example energy changes are expressed using $\eta_c$ symbolically; illustrative efficiencies remain separate configuration decisions.

### 8.2 Items still requiring engineering validation

- PV measurement boundary (DC vs AC) and PV inverter topology/ratings (EV-01).
- Battery coupling arrangement, AC/DC power-limit boundary and efficiency scope (EV-02).
- Meter/measurement boundaries and electrical single-line arrangement (EV-03).
- Actual grid import limit and building load sufficiency (EV-04).
- Actual tariff/billing structure (EV-05); V1 remains energy-only hourly tariff.
- Non-zero battery degradation-cost calibration (EV-06).
- MR-01 correction and Solar Surplus Charging (MR-02) were approved by the project owner on 2026-12-24 and incorporated into `docs/04-optimization-model.md`; common AC boundary and physical engineering items remain subject to validation.

No specification or assumption in this proposal is approved engineering information. No formula in `docs/04-optimization-model.md`, code, configuration, dataset or dependency was changed; no Git commit or push was performed.
