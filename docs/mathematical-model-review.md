# Mathematical Model Review and Validation

**Document:** `docs/mathematical-model-review.md`  
**Phase:** 05 — Mathematical Model Review and Validation  
**Status:** Phase 05 review complete — MR-01 and MR-02 approved by project owner on 2026-12-24; model specification updated; technical/engineering follow-ups remain  
**Date:** 2026-12-24  
**Model reviewed:** `docs/04-optimization-model.md` v1.0 (Draft)  
**Related documents:** `docs/05-input-dataset-specification.md`, `docs/architecture/system-architecture.md`, `docs/decision-log.md`, `docs/requirements.md`, `docs/functional-requirements.md`, `docs/non-functional-requirements.md`

> **Important:** This is the Phase 05 review report. **Project owner decisions (2026-12-24):** MR-01 electrical energy-balance correction was approved and incorporated into `docs/04-optimization-model.md` §8.2/§12.1; MR-02 Solar Surplus Charging was approved and incorporated into `docs/04-optimization-model.md` §8.3/§12.2. The original findings are retained as the review record; other provisional/pending items remain subject to the recorded statuses.

---

## 1. Purpose and Scope

This review verifies the V1 mathematical formulation before implementation, in accordance with Roadmap Phase 05 and `AGENTS.md` §5. It covers:

- Objective function and two-stage optimization.
- Electrical energy balance.
- Solar PV allocation and curtailment.
- Battery SOC, efficiency, power limits and operating-mode constraints.
- Grid import limits and no-export boundary.
- Terminal SOC policies.
- Topology-dependent inverter constraints.
- Solar self-consumption policy and the comparison of Solar Allocation Charging vs Solar Surplus Charging.
- Potential infeasibility conditions and missing constraints.
- Validation requirements, approved assumptions and decisions required before implementation.

The review is limited to the documented mathematical specification. No optimization engine, test suite, dataset or configuration was created or modified in Phase 05.

---

## 2. Review Method

The review:

1. Read `docs/04-optimization-model.md` completely and mapped every equation/constraint to its variables, parameters and units.
2. Checked the equations algebraically for consistency with the declared common AC modeling boundary (§3 of the model).
3. Cross-checked the model against the dataset specification, system architecture, requirements and decision log.
4. Evaluated the Roadmap Phase 05 required considerations and the Phase 01/03 follow-up items.
5. Recorded findings and recommendations without silently changing formulas or engineering assumptions.

---

## 3. Executive Summary

The V1 formulation is broadly a linear MILP with clear variable definitions, explicit PV allocation, SOC tracking, charge/discharge exclusivity, grid import limits and a two-stage PV curtailment objective. Several items are properly bounded or explicitly conditional.

However, the review identified **one high-severity mathematical consistency issue** and several conditional/pending engineering decisions that must be resolved before implementation:

| ID | Finding | Severity | Status |
|---|---|---|---|
| MR-01 | Electrical energy balance omits PV-to-battery supply while including battery charging demand; algebraically inconsistent with PV allocation and E-03. | **High** | **Approved 2026-12-24 — correction applied to `docs/04`; MR-01 closed** |
| MR-02 | Solar Allocation Charging vs Solar Surplus Charging policy comparison is structurally complete at specification level, but final policy is not yet selected. | High | **Approved 2026-12-24 — Solar Surplus Charging selected and applied to `docs/04`; MR-02 closed** |
| MR-03 | Inverter constraints are topology-dependent, optional and currently inactive; parameter mapping and boundary assumptions remain unverified. | High | Pending Engineering Validation |
| MR-04 | Common AC bus and efficiency loss boundary are temporary modeling assumptions, not verified physical topology. | High | Pending Engineering Validation |
| MR-05 | Solar priority is objective-based and tie-broken by Stage 2, not a hard physical priority constraint; Solar Allocation allows grid import while PV is allocated to charging. | Medium | Document/decision required |
| MR-06 | Degradation cost uses AC-side throughput and an illustrative zero value only for initial tests; non-zero calibration is pending. | Medium | Provisional/Pending validation |
| MR-07 | Terminal SOC schema is provisional; policy behavior when the battery is disabled and reachability of target policy values need explicit treatment. | Medium | Provisional/Pending confirmation |
| MR-08 | Demand charges, fixed charges, taxes and complex tariff structures are excluded; only an energy-based hourly tariff is modeled. | Medium | Scope assumption — confirm for V1 |
| MR-09 | Grid import capacity sufficiency cannot be verified for actual building data; illustrative sample load is below illustrative limit, but actual limits are unknown. | Medium | Pending data/engineering validation |
| MR-10 | Verification requirements should explicitly include the solar charging equality and disabled-battery rules after model correction. | Low/Medium | Recommendation |
| MR-11 | Parameter naming/mapping for PV inverter and battery inverter limits is ambiguous (`max_ac_output_kw` vs $P^{PV,max}$; $P^{BESS,charge,max}$/$P^{BESS,discharge,max}$ vs battery power limits). | Medium | Documentation clarification / Pending Engineering Validation |
| MR-12 | Tolerance separation is documented, but V1 implementation must enforce no hidden defaults and clarify cost-validation tolerance handling. | Medium | Provisional configuration decision |

MR-01 and MR-02 were approved by the project owner on 2026-12-24 and the corresponding corrections were applied to `docs/04-optimization-model.md`. The V1 model must still not be treated as ready for implementation until the remaining provisional/engineering items (D-04 to D-06, D-08, D-09) and Phase 05 completion acceptance are resolved/tracked.

---

## 4. Boundary, Units and Data Parameter Review

| Item | Review result |
|---|---|
| Power units | kW for all power variables; kWh for stored energy; RM/kWh for tariff; RM for cost; hour for $\Delta t$. Consistent. |
| PV capacity vs output | Model correctly distinguishes installed PV capacity in kWp from hourly available PV output in kW; no substitution allowed. |
| Common AC bus | All power variables are declared at a common AC modeling boundary; temporary assumption recorded as D-08/INV-07, not a verified physical topology. |
| Efficiency boundary | $\eta_c$ and $\eta_d$ are applied at AC-side charging/discharging power; whether efficiencies include inverter/transformer losses depends on unverified physical topology. |
| SOC representation | SOC is stored energy in kWh, end of interval $t$; nominal capacity $E^{max}$ is the SOC% reporting denominator, not the upper operating limit. Consistent with D-10. |
| Sensor/meter boundary | Actual meter locations and physical measurement points remain unverified; logical measurement mapping is in the Phase 03 architecture document. |

---

## 5. Mathematical Equation Reference and Review Status

### 5.1 Summary Table

| Ref | Topic | Model reference | Review status |
|---|---|---|---|
| E-01 | PV allocation balance | §8.1 | **Pass** — conservation of available PV accounting. |
| E-02 | Current electrical energy balance | §8.2 | **Resolved — MR-01 corrected balance applied to `docs/04`**; original review found PV-to-battery supply omitted while retaining charging demand. |
| E-03 | Solar charging policy | §8.3 | **Resolved — Solar Surplus Charging approved and applied**; Solar Allocation Charging not selected. |
| E-04 | Battery SOC progression | §8.4 | **Pass** — consistent with AC-side efficiency interpretation; physical efficiency scope conditional on topology. |
| E-05 | SOC limits and configuration relationships | §8.5 | **Pass** — correct bounds; $E^{max}$ reporting role is clear. |
| E-06 | Maximum charging power and mode | §8.6 | **Pass** — enforces charging limit and mode. |
| E-07 | Maximum discharging power and mode | §8.7 | **Pass** — with E-06 prevents simultaneous charging/discharging. |
| E-08 | Grid import limit | §8.8 | **Pass** for import-only boundary; infeasibility must be reported when insufficient. |
| E-09 | Optional PV inverter limit | §8.9 | **Conditional / inactive** — boundary and topology unverified; may double-count if $PV^{avail}_t$ is already measured at the AC boundary; do not activate without verified specification. |
| E-10 | Optional battery inverter limits | §8.10 | **Conditional / inactive** — shares parameters with battery limits; missing distinct configuration mapping; topology unverified. |
| E-11 | Terminal SOC policies | §8.11 | **Pass with provisional schema** — values not fixed; schema and disabled-battery interaction require confirmation. |
| E-12 | Primary objective | §7.1 | **Pass conditional** — linear; energy-only tariff; degradation basis and zero-test value provisional. |
| E-13 | Stage 2 objective | §7.2 | **Pass conditional** — requires configured $\epsilon$ in RM; Stage 2 must not run without $\epsilon$; no hidden default. |
| E-14 | Battery disabled | §8.12 | **Provisional** — documented; reporting/validation must enforce no SOC-0 interpretation. |

### 5.2 Full Equation Reference

#### E-01 — PV allocation balance

$$
P^{PV,load}_t + P^{PV,charge}_t + P^{PV,curt}_t = PV^{avail}_t
$$

Allocation balance for available PV: available PV power is split between direct building supply, battery charging allocation and curtailment; all three allocation variables are non-negative.

#### E-02 — Current electrical energy balance (Issue MR-01)

$$
P^{PV,load}_t + P^{grid}_t + P^{discharge}_t = L_t + P^{charge}_t
$$

This is the **equation as reviewed in Phase 05** and is retained here as the historical finding with MR-01. It equated PV supplied to building, grid import and battery discharge with building load plus battery charging demand, but omitted the PV-to-battery supply term while E-03 was active. The approved correction is applied in `docs/04-optimization-model.md` §8.2; see MR-01 for the finding and resolution.

#### E-03 — Solar charging equality

$$
P^{charge}_t = P^{PV,charge}_t
$$

Under the current Solar Allocation Charging formulation, battery charging power is set equal to the PV power allocated to battery charging on the same AC-side accounting boundary. This is an accounting allocation constraint, not a physical electron trace.

#### E-04 — Battery SOC progression

$$
SOC_t = SOC_{t-1} + \eta_c P^{charge}_t \Delta t - \frac{P^{discharge}_t \Delta t}{\eta_d}
$$

For the first interval, with $SOC_0 = E^0$:

$$
SOC_1 = E^0 + \eta_c P^{charge}_1 \Delta t - \frac{P^{discharge}_1 \Delta t}{\eta_d}
$$

SOC is stored energy in kWh at the end of interval $t$; charging increases stored energy using $\eta_c$ and discharging decreases it using $\eta_d$.

#### E-05 — Battery SOC limits and configuration relationships

$$
E^{min} \leq SOC_t \leq E^{upper}
$$

$$
0 \leq E^{min} \leq E^{upper} \leq E^{max}
$$

$$
E^{min} \leq E^0 \leq E^{upper}
$$

These bounds constrain operating SOC and the initial SOC; $E^{max}$ is the nominal capacity used for SOC% reporting and is not the upper operating limit.

#### E-06 — Maximum battery charging power

$$
0 \leq P^{charge}_t \leq P^{charge,max} y_t
$$

When binary variable $y_t = 0$, charging is disabled; when $y_t = 1$, charging is limited by $P^{charge,max}$.

#### E-07 — Maximum battery discharging power

$$
0 \leq P^{discharge}_t \leq P^{discharge,max} (1 - y_t)
$$

When $y_t = 1$, discharging is disabled; E-06 and E-07 together prevent simultaneous battery charging and discharging.

#### E-08 — Grid import limit

$$
0 \leq P^{grid}_t \leq P^{grid,max}
$$

Grid import is non-negative and bounded by the configured maximum; grid export is not modeled in V1.

#### E-09 — Optional PV inverter limit (topology-dependent)

$$
P^{PV,load}_t + P^{PV,charge}_t \leq P^{PV,max}
$$

This optional limit is valid only when the defined variables pass through the same verified PV inverter boundary; it remains inactive without verified topology and equipment specifications.

#### E-10 — Optional battery inverter limits (topology-dependent)

$$
P^{charge}_t \leq P^{BESS,charge,max}
$$

$$
P^{discharge}_t \leq P^{BESS,discharge,max}
$$

These optional limits are conditional on a verified shared battery inverter arrangement; they remain inactive and require explicit parameter mapping before use.

#### E-11 — Terminal SOC policies

$$
\begin{aligned}
\text{cyclic:}\quad & SOC_{24} = E^0 \\
\text{minimum:}\quad & SOC_{24} \geq E^{terminal,min} \\
\text{target:}\quad & SOC_{24} = E^{terminal,target}
\end{aligned}
$$

The selected terminal SOC policy is configured explicitly; cyclic uses the initial stored energy, while minimum and target require configured values within the operating bounds.

#### E-12 — Primary objective

$$
\min Z = \sum_{t \in T} \Delta t \left[ C^{grid}_t P^{grid}_t + C^{deg} \left( P^{charge}_t + P^{discharge}_t \right) \right]
$$

The primary objective minimizes total grid electricity cost and battery degradation cost over the optimization horizon, using $\Delta t$ to convert power to energy.

#### E-13 — Stage 2 PV curtailment objective

$$
\min Z_2 = \sum_{t \in T} P^{PV,curt}_t \Delta t
\quad \text{subject to} \quad
Z \leq Z^* + \epsilon
$$

After the minimum primary cost $Z^*$ is obtained, Stage 2 minimizes total curtailed PV energy subject to preserving the primary cost within the configured tolerance $\epsilon$ (RM); Stage 2 must not run when $\epsilon$ is unset.

#### E-14 — Battery disabled behavior

$$
P^{charge}_t = P^{discharge}_t = P^{PV,charge}_t = 0
$$

When `battery.enabled: false`, battery flows are zero, battery SOC constraints and terminal SOC constraints are not applied, and reported SOC/SOC% are `null`, not zero.

---

## 6. Detailed Findings and Recommendations

### MR-01 — Electrical energy balance is algebraically inconsistent with PV-to-battery charging (High)

**Resolution (2026-12-24):** Project owner approved the recommended correction (D-MR-01 / D-17); the corrected balance is incorporated in `docs/04-optimization-model.md` §8.2 and the validation residual in §12.1. MR-01 is closed. The original finding is retained below for traceability.

**Observation:** The model contains three equations that apply simultaneously for an enabled battery:

- PV allocation (E-01):

$$
P^{PV,load}_t + P^{PV,charge}_t + P^{PV,curt}_t = PV^{avail}_t
$$

- Electrical balance (E-02, current):

$$
P^{PV,load}_t + P^{grid}_t + P^{discharge}_t = L_t + P^{charge}_t
$$

- Solar charging equality (E-03):

$$
P^{charge}_t = P^{PV,charge}_t
$$

Substituting E-01 and E-03 into E-02 shows that E-02 omits the PV-to-battery supply term while still including battery charging as a demand term:

$$
P^{PV,load}_t + P^{grid}_t + P^{discharge}_t = L_t + P^{PV,charge}_t
$$

The PV supply delivered to the common bus is $P^{PV,load}_t + P^{PV,charge}_t$ (assuming $P^{PV,charge}_t$ is measured at the same AC boundary as §3 requires), but only $P^{PV,load}_t$ is counted on the left-hand side.

**Illustrative one-interval check (synthetic numbers, not actual data):**

Suppose $PV^{avail} = 10\ \mathrm{kW}$, $L = 100\ \mathrm{kW}$, $P^{PV,charge} = P^{charge} = 10\ \mathrm{kW}$, $P^{PV,curt} = 0$, and $P^{discharge} = 0$ over one hour:

- E-01 gives $P^{PV,load} = 0\ \mathrm{kW}$.
- Current E-02 gives $0 + P^{grid} + 0 = 100 + 10$, so $P^{grid} = 110\ \mathrm{kW}$.
- Primary energy input is nominally $PV^{avail} + P^{grid} = 10 + 110 = 120\ \mathrm{kW}$, while the represented building load plus battery charging demand is $L + P^{charge} = 100 + 10 = 110\ \mathrm{kW}$. The $10\ \mathrm{kW}$ PV allocated to battery charging is not accounted for as a supply anywhere, producing a $10\ \mathrm{kW}$ per interval imbalance.

**Impact:** If implemented as written, the model can produce physically inconsistent dispatch, distorted grid import/cost and SOC results for enabled battery charging. It is not merely a wording issue; the feasible set and objective are affected when charging is nonzero.

#### Recommended Correction — Pending Project Owner Approval

Retain the common AC bus boundary and make the supply/demand accounting include PV-to-battery power on the supply side:

$$
P^{PV,load}_t + P^{PV,charge}_t + P^{grid}_t + P^{discharge}_t
= L_t + P^{charge}_t
$$

With E-03 ($P^{charge}_t = P^{PV,charge}_t$), this simplifies to:

$$
P^{PV,load}_t + P^{grid}_t + P^{discharge}_t = L_t
$$

This is consistent with all power quantities being measured at the common AC bus, with PV allocation including PV sent to battery, and with battery charging energy being supplied from the PV allocation rather than created from an omitted source.

An alternative interpretation that treats $P^{PV,charge}_t$ as a direct battery-side/DC flow outside the common AC bus would require revising §3 and §8.3 and defining a different measurement boundary; it is **not recommended** unless a verified topology justifies it. No alternative is adopted here.

**Affected future modules/tests (not present or modified in Phase 05):** `src/optimization/optimization_model.py`, `src/optimization/model_verification.py`, `src/optimization/result_processor.py`, `tests/test_optimization_model.py`, `tests/test_optimization_constraints.py`, and any exported cost/balance validation tests.

**Decision outcome (2026-12-24):** Approved. The corrected balance equation has been applied to `docs/04-optimization-model.md`; no implementation code exists yet.

---

### MR-02 — Solar Allocation Charging vs Solar Surplus Charging comparison (High; decision required)

**Resolution (2026-12-24):** Project owner approved **Solar Surplus Charging** for V1 (D-MR-02 / D-07). The formulation is documented in `docs/phase-05-solar-surplus-charging-proposal.md` and incorporated in `docs/04-optimization-model.md` §8.3 and §12.2. MR-02 is closed; the comparison below is retained as the Phase 05 review record.

See §8 for the full comparison. At the time of this review, the existing formulation was **Solar Allocation Charging** (E-03): an accounting allocation, not a physical trace of electrons, which did not guarantee charging only from PV surplus after serving building load. Grid import could serve load while available PV was allocated to charging. Solar Allocation Charging was not selected.

---

### MR-03 — Inverter constraints and topology (High; conditional/inactive)

- PV inverter constraint E-09 is appropriate only if the defined variables cross the same verified PV inverter boundary.
- If `pv_available_kw` is already measured at the inverter AC output, applying E-09 as an additional limit may duplicate or conflict with the input boundary.
- Battery inverter constraints E-10 use $P^{BESS,charge,max}$ and $P^{BESS,discharge,max}$, which are not defined separately in the parameter table or YAML schema; they are currently represented only conceptually by battery maximum charging/discharging parameters.
- No shared-inverter constraint is specified for a hybrid topology.
- No physical topology, inverter arrangement or shared/separate inverter assumption is verified.

**Recommendation:** Keep E-09 and E-10 inactive (`max_ac_output_kw: null`; no topology selected) until verified Phase 03/engineering information is available. Define distinct configuration mappings and test cases only after topology approval. Do not assume all equipment shares one inverter.

---

### MR-04 — Common AC bus and efficiency boundary (High; temporary assumption)

- All model power variables are declared at a common AC bus, but this remains a temporary mathematical assumption (D-08/INV-07).
- $\eta_c$ and $\eta_d$ apply to AC-side charging/discharging power in E-04. Whether these efficiencies include inverter, transformer or battery-pack losses is not verified.
- If input data is DC-side PV output or battery power limits are DC-side, the conversion path and losses must be defined before using actual data.

**Recommendation:** Retain the temporary assumption for synthetic V1 modeling only; do not claim physical accuracy for an actual building until topology, measurement boundaries and efficiency scope are verified and approved.

---

### MR-05 — Solar priority representation and Solar Allocation limitation (Medium)

- There is no hard constraint forcing PV to serve building load before battery charging or forcing a lexicographic PV self-consumption priority.
- Cost minimization encourages PV use when grid tariff is positive, and Stage 2 minimizes total PV curtailment subject to $Z \leq Z^* + \epsilon$.
- Solar Allocation Charging allows grid import to serve load while PV is allocated to charging. Under time-varying energy tariffs, this can create cost arbitrage behavior that is physically indistinguishable from grid charging at the common AC bus; it is a known limitation recorded in D-07.
- It is also possible for Stage 2 to select a different dispatch within $\epsilon$ that changes battery/PV allocation while remaining within primary cost tolerance; this is an accepted two-stage trade-off but must be tested.

**Recommendation:** Document explicitly that "solar self-consumption priority" is implemented through objective minimization plus Stage 2 curtailment minimization, not as a physical flow guarantee. Owner must select or reject the final charging policy in MR-02 before implementation.

---

### MR-06 — Battery degradation cost basis and calibration (Medium)

- E-12 applies $C^{deg}$ to AC-side throughput $P^{charge}_t + P^{discharge}_t$ times $\Delta t$, consistent with the approved provisional basis D-09.
- $C^{deg} = 0$ in the illustrative configuration is for initial technical tests only; it is not evidence that cycling costs nothing.
- Non-zero degradation cost calibration, battery replacement/warranty basis and whether throughput should be AC-side or internal-side remain engineering decisions.

**Recommendation:** Keep the formula basis as documented until calibration is approved; include sensitivity tests for zero and non-zero $C^{deg}$; do not present $C^{deg} = 0$ as an actual economic assumption.

---

### MR-07 — Terminal SOC schema and feasibility (Medium; provisional)

- E-11 supports cyclic, minimum and target policies; the YAML schema keys are accepted provisionally (D-04).
- Cyclic SOC ($SOC_{24} = E^0$) is recommended as the baseline subject to feasibility testing; if the battery is disabled, terminal SOC constraints are not applied (D-06).
- Policy B/C reachability can be infeasible due to available PV, charge power, SOC bounds and horizon; the model must report infeasibility rather than relax the policy.
- The documented schema should explicitly state whether non-cyclic policy fields with `battery.enabled: false` are rejected or ignored; currently they are not applied, but validation behavior should be explicit.

**Recommendation:** Confirm the terminal SOC policy behavior when disabled; retain no-default rule; test cyclic, minimum, target and unreachable terminal SOC cases.

---

### MR-08 — Tariff and demand charges (Medium; scope boundary)

- E-12 uses an energy-only hourly tariff $C^{grid}_t$ in RM/kWh.
- Demand charges, fixed charges, taxes and other billing components are excluded; complex time-of-use billing structures are not modeled unless separately approved.
- Negative tariffs are rejected in V1 (D-11).
- Hourly tariff variation is supported by the input column and can be used for synthetic time-of-use test profiles, but it does not represent a verified utility tariff or demand-charge calculation.

**Recommendation:** Confirm demand charges remain excluded from V1 objective; if included later, define new variables/constraints and update objective and tests via change control.

---

### MR-09 — Grid import capacity sufficiency (Medium; data-dependent)

- E-08 bounds grid import; if $P^{grid,max}$ is insufficient to serve load after PV and battery discharge, the model becomes infeasible by design.
- The illustrative sample in `docs/05-input-dataset-specification.md` has a maximum load below the illustrative grid limit, but this is synthetic/illustrative and does not verify any actual building.
- No artificial load shedding is permitted without explicit approval and documented interpretation.

**Recommendation:** Keep infeasibility reporting explicit; include grid-limit-reached/infeasible test scenarios; obtain actual verified grid limit before real-data use.

---

### MR-10 — Verification coverage additions (Low/Medium)

The validation requirements in §12 of the model are appropriate but should explicitly include, after any approved model update:

- Check of the solar charging allocation equality $P^{charge}_t = P^{PV,charge}_t$ where applicable.
- Check that E-02 (or approved corrected balance) and E-01 pass simultaneously in independent verification.
- Check that `battery.enabled: false` yields zero battery flows, `null` SOC/SOC%, no terminal SOC battery constraint, and no interpretation as SOC 0.
- Check that Stage 2 does not run when $\epsilon$ is unset and residual validation does not pass when $\tau$ is unset.
- Check that objective/cost is independently recalculated and compared to the model objective (including degradation cost when non-zero).

---

### MR-11 — Parameter mapping ambiguities (Medium)

- `max_ac_output_kw` in `docs/05-input-dataset-specification.md` maps conceptually to $P^{PV,max}$ in `docs/04` §8.9; the mapping should be explicit and remain `null` until verified.
- $P^{BESS,charge,max}$ and $P^{BESS,discharge,max}$ in §8.10 are not separately defined in the parameter table/YAML; clarify whether they are distinct from $P^{charge,max}$/$P^{discharge,max}$ and how they map to configuration.
- Battery power limits and efficiency values must be documented as AC-side or DC-side only when the physical topology is verified.

**Recommendation:** Add explicit mapping/definition only after owner approval; do not enable ambiguous constraints in implementation.

---

### MR-12 — Tolerance governance (Medium; provisional)

- $\epsilon$ is the Stage 2 objective tolerance in RM; $\tau$ is the validation residual tolerance in kW; solver feasibility tolerance is separate with solver-defined semantics/units (D-05).
- No numeric values are set; no hidden defaults are allowed.
- Stage 2 must not run when $\epsilon$ is unset; validation must not report pass when $\tau$ is unset.
- Cost validation compares independently recalculated costs; if a tolerance is required for that comparison, define it explicitly in RM in a later approved configuration decision rather than reusing $\tau$ (kW).

**Recommendation:** Retain separate keys and blocking behavior; define cost-validation comparison policy before implementation.

---

## 7. Required Roadmap Phase 05 Model Considerations

| Required consideration | Finding / answer |
|---|---|
| PV and battery power variables use consistent measurement boundaries? | **Conditional:** all model variables use the temporary common AC boundary; physical DC/AC boundaries and efficiency paths are unverified. MR-01 must be resolved for algebraic consistency. |
| Inverter constraints reflect proposed electrical topology? | **No verified topology exists.** E-09/E-10 remain optional/inactive; do not assume a shared inverter. |
| Solar priority explicitly represented or only encouraged by objective? | **Not a hard constraint.** Cost objective encourages PV use; Stage 2 minimizes PV curtailment subject to primary cost tolerance. Solar Allocation allows grid import while PV is allocated to charging. |
| Battery degradation cost calibrated or temporarily zero? | **Temporarily zero illustrative value only; not calibrated.** AC throughput basis retained provisionally; non-zero calibration pending. |
| Cyclic terminal SOC appropriate for selected simulation? | **Recommended baseline subject to feasibility testing.** Not universally appropriate; target/min policies and disabled-battery interaction must be configured explicitly. |
| Grid import capacity sufficient for modeled building load? | **Cannot verify for actual building.** Illustrative sample load is below illustrative limit, but actual limit/data unknown; infeasibility must be reported clearly. |
| Demand charges excluded from current objective? | **Yes.** E-12 is energy-only hourly tariff; demand/fixed charges, taxes and complex tariff structures are excluded unless later approved. |

---

## 8. Phase 05 Comparison: Solar Allocation Charging vs Solar Surplus Charging

### 8.1 Solar Allocation Charging (current formulation)

- **Definition:** Current E-03 ($P^{charge}_t = P^{PV,charge}_t$) combined with PV allocation E-01 and balance E-02 (to be corrected per MR-01).
- **Nature:** Accounting allocation of available PV energy to battery charging; not a physical trace of electrons.
- **Key behavior:** Grid import may serve building demand while available PV is allocated to battery charging. The model does not guarantee that charging occurs only from PV surplus after building load is served.
- **Feasible charging conditions:** Battery can be assigned PV allocation whenever available PV exists (subject to allocation, power limits, SOC, terminal SOC, objective and Stage 2). Under time-varying tariffs this may create an apparent arbitrage where PV is assigned to charging while grid serves load.
- **Strengths:** Simple linear constraint compatible with the current MILP; transparent accounting; avoids unverified physical topology assumptions; matches current architecture boundary as a temporary model.
- **Risks:** "Solar-only charging" phrase can be misunderstood as physical guarantee; potential tariff arbitrage; grid import while charging; requires explicit limitation documentation (already recorded in D-07/model §8.3).

### 8.2 Solar Surplus Charging (alternative interpretation)

- **Definition under review:** Battery charging permitted only from PV power remaining after serving building demand; exact linear constraints have **not** been finalized or approved.
- **Key behavior:** If PV availability is less than or equal to building load, battery charging from PV would be restricted; charging would occur only during PV surplus conditions, subject to battery room and limits. A possible linear direction must explicitly define how PV serves load first and how grid import/discharge interact; it must be drafted and reviewed before adoption.
- **Strengths:** Closer to a literal "charge only from PV surplus" operating rule; reduces accounting arbitrage where PV is assigned to charging while load is served by grid.
- **Risks/costs:** Narrower feasible set; may reduce battery flexibility and increase curtailment when surplus cannot be absorbed; may make terminal SOC targets infeasible; exact mathematical encoding may require additional constraints or variables and must remain linear; may change objective outcomes and tests; requires owner approval and model/document update.

### 8.3 Comparison summary

| Criterion | Solar Allocation Charging (current) | Solar Surplus Charging (candidate) |
|---|---|---|
| Mathematical formulation | E-03 equality with E-01 and corrected E-02 | Not yet finalized; must define surplus/priority constraints explicitly |
| Physical meaning | Accounting allocation only | Intended to reflect charging from PV surplus after load |
| Grid import while charging | Allowed by accounting; may occur | Intended to be restricted by surplus condition |
| Tariff arbitrage risk | Present under time-varying tariffs | Reduced if strictly encoded |
| PV-surplus guarantee | No | Intended yes, subject to approved formulation |
| Feasible set | Broader | Narrower |
| Impact on terminal SOC feasibility | More flexible | Potentially more infeasible |
| Implementation impact | Current equations retained | Requires new constraints/variables and test updates after approval |
| Status | Current formulation documented with limitation; final policy pending | Under evaluation; no formula changed now |

### 8.4 Phase 05 conclusion and post-review decision

- The structural comparison was completed in Phase 05 without changing formulas at that time.
- **Post-review decision (2026-12-24):** Project owner approved **Solar Surplus Charging** for V1 (D-MR-02 / D-07). The complete formulation is in `docs/phase-05-solar-surplus-charging-proposal.md` and has been incorporated into `docs/04-optimization-model.md` §8.3 and §12.2.
- Solar Allocation Charging was not selected; its limitation (grid import may serve load while PV is allocated to charging) remains part of the review record.
- A numerical comparison using synthetic profiles may still be performed after Phase 06/08 implementation as validation, but it is not a prerequisite for the recorded policy decision.
- The common AC modeling boundary remains a temporary assumption requiring engineering verification (D-08/INV-07).

---

## 9. Approved Assumptions Used as Review Basis

The following assumptions are already approved in the project documents and are not new engineering assumptions introduced by this review:

| ID | Approved assumption | Source |
|---|---|---|
| AA-01 | V1 scope includes solar PV, BESS, grid import and building electrical load only; CHP, thermal systems, boilers, grid export, AI forecasting, real-time control and multi-building optimization are excluded. | `AGENTS.md` §4; `docs/scope-and-exclusions.md` |
| AA-02 | V1 is an offline/scheduled hourly optimizer using supplied input data with a 24-hour daily horizon and 1-hour intervals; it is not a real-time controller. | `docs/04` §2.3, §4; `docs/05` §3.3; `docs/scope-and-exclusions.md` |
| AA-03 | Grid operation is import-only; grid export is disabled and negative tariffs are rejected in V1. | `docs/04` §2.3, §8.8; `docs/05` §6.4; D-11 |
| AA-04 | Battery SOC is represented as stored energy in kWh; nominal battery capacity is the SOC% reporting denominator and is distinct from the permitted operating range. | `docs/04` §5.2, §8.5; D-10 |
| AA-05 | Illustrative equipment/configuration values are synthetic/development values only, not actual building or equipment specifications; actual data requires project owner approval. | `AGENTS.md` §2.2, §6.3; Roadmap §3.2 |
| AA-06 | Available PV input is defined at the stated AC modeling boundary; installed capacity in kWp must not be substituted directly for hourly kW output. | `docs/04` §3; `docs/05` §3.1, §6.3 |
| AA-07 | The existing reference sketch is reference material only; CHP shown there is a V2/future concept. | D-14 / INV-13; `docs/architecture/system-architecture.md` |
| AA-08 | Dependency/toolchain pinning, `.gitignore` and HiGHS installation are planned for later phases; no dependency is installed in Phase 05. | D-16 / INV-14 |
| AA-09 | Illustrative/synthetic datasets must be clearly labelled and never presented as measured building performance. | `AGENTS.md` §6.2; `docs/05` §7 |

---

## 10. Provisional and Pending Items (Not Approved as Final Engineering Specifications)

The following remain unresolved and must not be treated as final engineering requirements:

| Item | Current status | Related decision |
|---|---|---|
| Terminal SOC schema values and disabled-battery validation handling | Provisional | D-04 / INV-03 |
| $\epsilon$, $\tau$ and solver tolerance values; no hidden defaults | Provisional | D-05 / INV-04 |
| Disabled-battery behavior details and output semantics | Provisional | D-06 / INV-05 |
| Solar Allocation vs Solar Surplus final policy | **Approved — Solar Surplus Charging selected 2026-12-24** | D-07 / INV-06 |
| Physical topology, inverter arrangement, measurement boundary and efficiency scope | Pending Engineering Validation | D-08 / INV-07 |
| Degradation cost AC basis retained; non-zero calibration | Provisional | D-09 / INV-08 |
| Actual tariff, demand charges and billing components | Open / requires verified data | ASM-009 |
| Actual building/equipment data | Open / requires approval | ASM-007 |

---

## 11. Validation Requirement Recommendations

Before implementation is considered complete, validation should verify at minimum:

1. E-01 PV allocation balance and non-negativity for every interval.
2. Approved E-02 electrical balance (corrected per MR-01 if approved) within $\tau$; if $\tau$ is unset validation cannot pass.
3. E-03 solar charging equality where applicable under the selected policy.
4. SOC equation, initial SOC, SOC bounds and terminal SOC policy for enabled battery.
5. Charge/discharge power bounds and exclusive operating mode.
6. Grid import limits and zero grid export.
7. Independent recalculation of grid cost and degradation cost and comparison with the objective.
8. Stage 2 curtailment objective and no execution when $\epsilon$ is unset.
9. Disabled-battery behavior: zero flows, `null` SOC/SOC%, no terminal SOC constraint, no SOC-0 interpretation.
10. Infeasibility cases: grid limit insufficient, unreachable terminal SOC, invalid SOC/config, unavailable solver.
11. Scenario profiles required by Roadmap Phase 12 and the six planned synthetic profiles (Phase 06 planning): solar surplus charging, solar deficit discharging, SOC limits, battery power limits, time-of-use tariff and battery disabled.
12. All numerical tolerances configured explicitly with correct units; no hidden defaults.

These are recommendations for update after project owner approval; no test code or model changes were created in Phase 05.

---

## 12. Decisions Requiring Project Owner Approval

| Decision ID | Decision required | Recommendation / impact |
|---|---|---|
| D-MR-01 | **Approved 2026-12-24:** correction of electrical energy balance E-02 to include the PV-to-battery supply term on the supply side. | Applied to `docs/04-optimization-model.md` §8.2/§12.1; common AC boundary remains temporary assumption requiring engineering verification. |
| D-MR-02 | **Approved 2026-12-24:** Select final V1 battery charging policy — **Solar Surplus Charging**. | Applied to `docs/04-optimization-model.md` §8.3/§12.2; full proposal in `docs/phase-05-solar-surplus-charging-proposal.md`. |
| D-MR-03 | Confirm terminal SOC policy behavior and disabled-battery interaction; retain provisional schema and no-default rules. | Finalize validation rules and update model/config spec only after approval. |
| D-MR-04 | Confirm tolerance governance and define any cost-validation tolerance policy; do not set numeric values without justification. | Preserve $\epsilon$ (RM), $\tau$ (kW) and solver tolerance separation; no hidden defaults. |
| D-MR-05 | Confirm degradation cost AC throughput basis, zero-test-only meaning and later calibration requirements. | Retain basis; non-zero value requires engineering validation. |
| D-MR-06 | Confirm topology-dependent inverter constraints remain inactive until verified topology/equipment information is available; clarify parameter mappings. | Do not activate E-09/E-10 without verified specs; no shared-inverter assumption. |
| D-MR-07 | Confirm demand charges/fixed charges/taxes remain excluded from V1 objective and how actual tariff data will be validated. | Energy-only hourly tariff for V1; separate future approval for demand charges. |
| D-MR-08 | **Approved 2026-12-24:** updates to `docs/04-optimization-model.md` after D-MR-01 and D-MR-02 resolution. | Corrected electrical balance and Solar Surplus Charging incorporated in `docs/04-optimization-model.md`; remaining D-MR-03 to D-MR-07 items remain tracked. |

---

## 13. Phase 05 Status and Deliverables

- **Review report:** this document (`docs/mathematical-model-review.md`).
- **Mathematical equation reference:** §5 of this document.
- **Approved assumptions list:** §9 of this document.
- **Updated model specification:** **Applied 2026-12-24** — `docs/04-optimization-model.md` §8.2/§12.1 (MR-01 corrected electrical balance) and §8.3/§12.2 (MR-02 Solar Surplus Charging) updated after project owner approval.
- **Implementation/tests:** None created or run in Phase 05.
- **Formula changes:** Approved MR-01 and MR-02 changes applied to `docs/04-optimization-model.md` only; no code implementation exists.
- **Status:** Pending Review — awaiting owner acceptance of remaining Phase 05 follow-ups and completion.

No source code, dataset, configuration, dependency or Git commit/push was produced or performed in Phase 05.
