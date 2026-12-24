# V1 Energy System Architecture

**Document:** `docs/architecture/system-architecture.md`  
**Phase:** 03 — Energy System Architecture  
**Status:** Approved as Logical/Reference Architecture V1 by project owner on 2026-12-24 — Physical Engineering Architecture not verified  
**Date:** 2026-12-24  
**Related documents:** `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/scope-and-exclusions.md`, `docs/decision-log.md`, `diagrams/system-architecture.mmd`, `diagrams/energy-flow.mmd`

> **Architectural status:** This document defines the **V1 logical/reference energy architecture** consistent with the current mathematical model. It is **not** a verified physical design, construction-ready drawing or specification of Wisma TNB or any other actual building. The common AC bus is a temporary mathematical modeling assumption pending engineering validation (D-08 / INV-07). No actual equipment ratings, locations, inverter topology or measurement meter identities are assumed.

---

## 1. Purpose and Scope

This architecture document describes:

1. The relationship between building electrical load and the solar PV system.
2. The logical battery energy storage arrangement.
3. The grid connection and import-only boundary.
4. Electrical energy flows represented by the V1 model.
5. The assumed AC/DC modeling boundary and unverified physical conversion paths.
6. The inverter arrangement status and constraints that depend on it.
7. The logical measurement/power-quantity points required by the V1 model.
8. The engineering information required to verify a real physical topology.

The architecture is limited to V1 components: solar PV, battery energy storage, electricity grid import and building electrical load. CHP, thermal systems, boilers, grid export, AI forecasting, real-time control and multi-building optimization are excluded.

---

## 2. Architectural Principles and Constraints

- All V1 electrical power variables are defined at a **common AC electrical bus/modeling boundary** unless explicitly stated otherwise (`docs/04-optimization-model.md` §3). This is a temporary modeling assumption, not a verified physical topology.
- The V1 model uses supplied hourly input data and performs offline/scheduled optimization; it does not perform real-time equipment control or actuation.
- Grid export is disabled in V1. Available PV that is not supplied to load or battery charging must be curtailed.
- V1 uses **Solar Surplus Charging** (approved by project owner 2026-12-24, MR-02 / D-07): PV serves the building load first, and battery charging is permitted only from PV surplus remaining after serving building load. Grid charging is not permitted in V1, and grid import does not serve building load while PV is allocated to battery charging. This is a mathematical operating policy on the logical common AC modeling boundary, not a verified physical charging topology; the common AC bus remains a temporary assumption requiring engineering verification (D-08/INV-07).
- All power and energy quantities retain explicit units: kW for power, kWh for stored energy, kWp for installed PV capacity, RM/kWh for tariff and RM for cost.
- Installed PV capacity in kWp is not substituted directly for hourly available PV output in kW.
- Do not assume that PV and battery equipment share a single inverter, or any specific inverter arrangement, unless a selected topology explicitly supports that arrangement.
- Actual equipment specifications, measurement boundaries, meter locations and building layout are not invented here.

---

## 3. System Boundary and Components

### 3.1 Logical boundary

The V1 energy system is bounded by:

- **Input boundary:** hourly building electrical demand, hourly available PV output at the defined AC modeling boundary, hourly energy tariff and configuration parameters.
- **Supply boundary:** utility grid import connection, solar PV system and battery energy storage connected logically at the common AC modeling boundary.
- **Demand boundary:** building electrical load.
- **Output boundary:** allocated PV, grid import, battery charge/discharge, SOC, curtailment, costs and verification results.

The physical location of meters, switchboards, inverters, transformers, batteries and PV arrays is outside the current verified scope.

### 3.2 Component relationships

| Component | Logical relationship in V1 | Status / limitation |
|---|---|---|
| Building electrical load | Receives electrical energy from the common AC modeling boundary; hourly demand `L_t` is an exogenous input | Aggregated load only; no internal distribution, circuits or building layout specified |
| Solar PV system | Supplies available PV power `PV^{avail}_t` at the AC modeling boundary; allocated to building load, battery charging or curtailment | DC/AC conversion path and measurement boundary not verified; no panel layout or capacity specification assumed |
| Battery Energy Storage System (BESS) | Stores energy as SOC in kWh; charges from allocated PV and discharges to the common AC modeling boundary; power and SOC limits apply | Conversion topology, AC/DC power rating basis and physical arrangement not verified |
| Utility grid | Supplies imported power `P^{grid}_t` to the common AC modeling boundary; export disabled | Actual connection point, voltage level, meter and utility-approved import limit not specified |
| Common AC modeling boundary | Logical bus where all power variables are compared and electrical balance is enforced | Temporary mathematical assumption pending topology verification; not a verified shared physical bus or shared inverter |

### 3.3 Relationship between building load and solar PV

The building load and PV system interact only through the modeled common AC boundary in V1:

1. Available PV power is allocated among:
   - PV supplied directly to building load;
   - PV allocated to battery charging;
   - PV curtailed.
2. Building demand is served by PV supplied to load, battery discharge and grid import.
3. Grid import makes up the remaining demand subject to the configured import limit.
4. If available PV exceeds what can be used or stored, the excess is curtailed because grid export is disabled.
5. Cost minimization and the second-stage PV curtailment minimization determine dispatch; the model does not assume physical priority of electricity flow beyond the documented allocation equations.

The logical PV allocation is defined by model §8.1 and the electrical balance by §8.2.

---

## 4. Electrical Energy Flows

The V1 logical energy flows are represented in `diagrams/energy-flow.mmd` and follow the mathematical model:

### 4.1 PV allocation accounting

Available PV power is split among direct building supply, battery charging and curtailment:

```text
PV_available (kW)
  ├── PV to building load (kW)
  ├── PV to battery charging from surplus (kW)  ──> Battery charge interface (Solar Surplus Charging)
  └── PV curtailed (kW)
```

### 4.2 Electrical balance at the common AC modeling boundary

The power supplied to the modeling boundary must equal the power consumed plus battery charging:

```text
PV to building + Grid import + Battery discharge
    = Building load + Battery charge
```

### 4.3 Battery energy flow

- Charging power increases stored energy after charging efficiency.
- Discharging power decreases stored energy accounting for discharging efficiency.
- Charging and discharging are mutually exclusive via the binary operating-mode variable.
- SOC is reported in kWh and as a percentage using nominal battery capacity as documented; the nominal capacity is not the upper operating SOC limit.

### 4.4 Grid and curtailment flow boundaries

- Grid provides import only; no export path exists in V1.
- Curtailed PV is not delivered to load, battery or grid; it is accounted for in the PV allocation balance.
- When the battery is disabled, all battery flows are zero, SOC and SOC% are reported as `null`, and no battery terminal SOC constraint is applied (D-06). Reports/dashboard must not display this as 0% SOC.

---

## 5. AC/DC Boundary and Inverter Arrangement

### 5.1 Current modeling boundary

All V1 power variables are defined on the **AC side** of the common modeling boundary:

- `pv_available_kw` is available PV output at the defined AC modeling boundary, not automatically DC output or installed kWp.
- `battery_charge_kw` and `battery_discharge_kw` are modeled at the common AC boundary; the current SOC equation applies charging/discharging efficiencies on this basis.
- `grid_import_kw`, `building_load_kw`, PV allocation and curtailment are compared on the same AC modeling basis.

This boundary is a **temporary mathematical assumption** (D-08 / ASM-001). It does not establish whether actual equipment is AC-coupled, DC-coupled or hybrid, nor where conversion losses physically occur.

### 5.2 Inverter arrangement

The V1 architecture **does not select or assume a specific inverter topology**. In particular:

- It does not assume that PV and battery share a single inverter.
- It does not assume that PV has a separate inverter from the battery.
- It does not assume a hybrid inverter arrangement.
- It does not assume inverter efficiency, rating, oversizing or conversion path.

The model has topology-dependent inverter constraints in `docs/04-optimization-model.md` §8.9 and §8.10. These constraints are optional and **must remain inactive** unless verified topology and equipment specifications are provided and explicitly configured (`max_ac_output_kw: null` in the illustrative configuration).

### 5.3 Required engineering information to verify topology

The following information must be obtained and verified before a physical topology or active inverter constraint can be documented:

| Area | Required verified information |
|---|---|
| PV system | Whether `pv_available_kw` is based on DC output, AC inverter output or a meter reading; conversion/measurement boundary; actual inverter topology, number of inverters and ratings |
| Battery system | AC-coupled, DC-coupled or hybrid arrangement; whether power limits are AC-side or DC-side; whether battery has its own inverter or shares conversion equipment |
| Inverter/shared equipment | Whether PV and battery share any converter/inverter; any shared AC-side power limit; conversion efficiency scope for charging/discharging |
| Efficiency definition | Whether `η_c` and `η_d` include only battery losses or also inverter/transformer/conversion losses |
| Metering | Physical locations and measurement boundaries for building load, PV, battery and grid import meters; whether import/export or net measurements are available |
| Grid connection | Actual connection point, switchboard/transformer arrangement, contracted/verified import limit and any export-control hardware |
| Building layout | Actual equipment locations, routes and electrical single-line diagram (not part of V1 software assumption) |

No values for these items are assumed in this document.

---

## 6. Logical Measurement Points and Data Mapping

The following table defines where each V1 model quantity is defined logically and whether an actual physical meter location is known. No physical meter, identifier or location is assumed.

| Quantity | Model variable/input | Logical boundary | Physical measurement status |
|---|---|---|---|
| Building load | `building_load_kw` / `L_t` (kW) | Building demand at common AC modeling boundary | Aggregated hourly input only; actual meter/boundary unverified |
| Available PV | `pv_available_kw` / `PV^{avail}_t` (kW) | AC modeling boundary | Actual DC/AC boundary and meter unverified |
| PV to building | `pv_to_load_kw` / `P^{PV,load}_t` (kW) | AC modeling boundary allocation | Model-calculated allocation; not necessarily separately metered |
| PV to battery | `pv_to_battery_kw` / `P^{PV,charge}_t` (kW) | AC modeling boundary allocation | Model-calculated allocation; actual charging path unverified |
| PV curtailed | `pv_curtailed_kw` / `P^{PV,curt}_t` (kW) | AC modeling boundary accounting | Model-calculated; curtailment mechanism not specified |
| Grid import | `grid_import_kw` / `P^{grid}_t` (kW) | Common AC modeling boundary / grid connection | Actual grid meter and connection unverified |
| Battery charging | `battery_charge_kw` / `P^{charge}_t` (kW) | Common AC modeling boundary | Actual battery meter/boundary unverified |
| Battery discharging | `battery_discharge_kw` / `P^{discharge}_t` (kW) | Common AC modeling boundary | Actual battery meter/boundary unverified |
| Battery stored energy | `battery_soc_kwh` / `SOC_t` (kWh) | Internal battery state, end of interval | State calculated by model; not a direct meter measurement |
| Grid tariff | `grid_tariff_rm_per_kwh` / `C^{grid}_t` (RM/kWh) | Energy tariff input for interval | Actual tariff/billing components unverified |
| Battery degradation cost | `C^{deg}` (RM/kWh throughput) | Objective parameter | Configuration value; zero only for initial technical tests |

---

## 7. Battery Energy Storage Arrangement

- The BESS is modeled as a bidirectional energy storage element at the logical common AC boundary with charging and discharging power limits and SOC state in kWh.
- **Solar Surplus Charging policy (approved 2026-12-24):** PV serves building load first; only PV surplus remaining after serving building demand may charge the battery; grid charging is not permitted in V1. Under the common AC modeling boundary, when PV covers the full building load, grid import and battery discharge are zero and surplus PV is either charged (subject to battery limits, SOC/terminal SOC and objective) or curtailed. This is a mathematical operating policy, not a verified physical charging topology or equipment arrangement; physical topology and measurements remain unverified.
- Simultaneous charging and discharging is prevented by the binary operating-mode constraint.
- SOC limits, initial SOC and configured terminal SOC policy apply when the battery is enabled.
- The actual physical arrangement (battery cabinets, room/area, separate or shared inverter, DC/AC coupling, voltage, capacity and ratings) is not specified and requires verified engineering information.
- The illustrative values in `docs/04-optimization-model.md` §10 and `docs/05-input-dataset-specification.md` §5.1 are development/synthetic values only, not actual battery specifications.

---

## 8. Grid Connection Arrangement

- The grid connection is modeled as an import-only supply at the logical common AC boundary.
- Grid export is disabled in V1; no export flow or net-metering model is included.
- Grid import is bounded by a configured operational limit; this limit must not be treated as an actual utility-approved or contracted limit unless verified.
- The V1 tariff is an energy-based hourly tariff in RM/kWh; demand charges, fixed charges, taxes and other billing components are excluded unless separately approved and modeled.
- Negative tariffs are rejected in V1 (D-11).
- The actual grid connection point, voltage level, transformer/switchgear arrangement, meter and protection scheme are outside the current verified scope.

---

## 9. Diagrams

- `diagrams/system-architecture.mmd` — logical V1 system architecture showing data inputs, provisional energy-system components, the common AC modeling boundary and offline optimization/output components.
- `diagrams/energy-flow.mmd` — logical PV allocation and electrical energy balance at the common AC modeling boundary.

Both diagrams are conceptual/logical Mermaid diagrams. They must not be treated as construction-ready electrical drawings or as evidence of installed equipment.

---

## 10. Consistency Check with V1 Mathematical Model

| Architecture element | V1 model reference | Consistency note |
|---|---|---|
| Common AC modeling boundary | `docs/04` §3 | All power variables defined at AC modeling boundary; temporary assumption recorded in D-08 |
| PV allocation | `docs/04` §8.1 | Available PV allocated to load, battery and curtailment with balance equation |
| Electrical balance | `docs/04` §8.2 | Supply equals load plus battery charging |
| Solar surplus battery charging | `docs/04` §8.3 | PV serves building load first; battery charging only from PV surplus; no grid battery charging; actual charging may be below maximum feasible depending on objective/SOC/terminal SOC/Stage 2; not physical topology guarantee |
| Battery SOC and limits | `docs/04` §8.4–§8.8 | SOC in kWh, efficiencies, limits, power bounds, exclusivity |
| Grid import/no export | `docs/04` §8.8; §2.3 | Import-only boundary aligned |
| Inverter constraints | `docs/04` §8.9–§8.10 | Topology-dependent and inactive until verified specifications exist |
| Terminal SOC | `docs/04` §8.11 | Policy configured explicitly; disabled battery constraints not applied |
| Disabled battery | `docs/04` §8.12 | Zero flows, null SOC/SOC%, no terminal SOC constraint |

---

## 11. Open Decisions and Architecture Dependencies

This architecture does not resolve, and must not be used to silently resolve, the following decisions. Statuses below match `docs/decision-log.md`.

### 11.1 Provisional decisions

- **D-04 / INV-03 — Provisional:** Terminal SOC schema is accepted provisionally; no engineering values are fixed and values must be supplied through approved configuration.
- **D-05 / INV-04 — Provisional:** ε (RM), τ (kW) and solver feasibility tolerance are separated; no numeric values or hidden defaults are fixed. Stage 2 requires ε; validation requires τ.
- **D-06 / INV-05 — Provisional:** Disabled-battery behavior: zero battery flows, `null` SOC/SOC%, no terminal SOC constraint; reports/dashboard must not show SOC 0.
- **D-09 / INV-08 — Provisional:** Current AC-side degradation throughput basis is retained; zero degradation cost is only for initial technical tests and non-zero calibration remains pending.

### 11.2 Pending Engineering Validation decisions

- **D-08 / INV-07 — Pending Engineering Validation:** Verified physical topology, AC/DC measurement boundary, inverter arrangement and efficiency/rating scope are required before activating inverter constraints or treating the common AC bus as a verified physical boundary.

### 11.2a Resolved decisions after Phase 05 review

- **D-07 / INV-06 — Resolved 2026-12-24:** Solar Surplus Charging selected for V1; formulation incorporated into `docs/04-optimization-model.md` §8.3.
- **D-17 / MR-01 — Resolved 2026-12-24:** corrected electrical energy balance including PV-to-battery on supply side incorporated into `docs/04-optimization-model.md` §8.2.

### 11.3 Other open items outside the architecture decision set

- **ASM-007 / ASM-009:** Actual building/equipment data and actual tariff/billing structure remain unverified and require project owner approval before use.
- **D-16 / INV-14 — Planned for Later Phase:** Dependency/toolchain pinning, `.gitignore` and HiGHS installation are later-phase implementation planning items, not architecture engineering decisions.

---

## 12. Approval Status

**Current document status:** Approved as **Logical/Reference Architecture V1** by the project owner on 2026-12-24. Physical Engineering Architecture remains **not verified**.

### 12.1 Logical/Reference Architecture approval

Project owner acceptance of this document would approve only the **logical/reference architecture basis** for subsequent phases:

- The documented logical energy components, energy flows, model boundary and traceability to `docs/04-optimization-model.md`.
- The common AC bus as a **temporary mathematical modeling assumption**.
- The open decisions and provisional/pending statuses recorded in §11.
- The use of the Mermaid diagrams as conceptual/logical diagrams.

### 12.2 Physical Engineering Architecture verification

Project owner approval of the Logical/Reference Architecture does **not** verify or approve a Physical Engineering Architecture. In particular it does not confirm:

- Physical AC/DC topology, coupling arrangement or electrical single-line design.
- Inverter topology, shared/separate conversion equipment or equipment ratings.
- Actual equipment specifications, capacities, efficiencies, locations or building layout.
- Physical measurement meter locations, identifiers or boundary details.
- Construction readiness or installation suitability.

Physical Engineering Architecture verification requires separate verified engineering information as listed in §5.3 and separate review/approval. Until then, topology-dependent inverter constraints remain inactive, the common AC bus remains a temporary assumption, and both diagrams remain conceptual/logical only.

### 12.3 Acceptance record

- **2026-12-24:** Project owner accepted Phase 03 Logical/Reference Architecture V1 and both Mermaid diagrams as reviewed/improved.
- **2026-12-24:** Project owner approved MR-01 (electrical balance correction) and MR-02 (Solar Surplus Charging); logical architecture policy references and diagrams updated to the approved policy. Physical Engineering Architecture remains unverified.
- This acceptance confirms only the logical/reference architecture basis; it does not confirm physical topology, inverter arrangement, physical measurement boundaries or equipment specifications.
- Phase 04 has not started.

No source code, formula, dataset, configuration or dependency was changed in Phase 03.
