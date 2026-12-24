# V1 Requirements

**Document:** `docs/requirements.md`  
**Phase:** 02 — Requirements and Scope Definition  
**Status:** Approved by project owner on 2026-12-24  
**Date:** 2026-12-24  
**Related documents:** `PROJECT-ROADMAP.md`, `AGENTS.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/decision-log.md`, `docs/scope-and-exclusions.md`, `docs/functional-requirements.md`, `docs/non-functional-requirements.md`

---

## 1. Purpose

This document defines the requirement framework for Version 1 (V1) of the Smart Energy Optimization System for Office Building. It identifies stakeholders, requirement identifiers, priorities, verification methods, statuses and traceability to the approved project documents.

V1 is an offline or scheduled hourly optimization system for an office building using solar PV, battery energy storage, electricity grid import and building electrical load. It is not a real-time equipment controller.

No actual building data, equipment specifications, tariffs, savings or payback periods are established by this document.

---

## 2. Source of Truth and Traceability

| Source | Authority for this phase |
|---|---|
| `PROJECT-ROADMAP.md` | Project sequence, phase objectives and deliverables |
| `AGENTS.md` | V1 scope, development, testing and approval rules |
| `docs/04-optimization-model.md` | V1 mathematical model |
| `docs/05-input-dataset-specification.md` | Input, configuration and output formats |
| `docs/decision-log.md` | Approved, provisional and pending project-decisions |
| `docs/scope-and-exclusions.md` | V1 scope boundaries and exclusions |
| `docs/functional-requirements.md` | Functional requirement register |
| `docs/non-functional-requirements.md` | Non-functional requirement register |

Where a requirement depends on a Provisional or Pending Engineering Validation decision, the dependency is recorded explicitly and the requirement must not silently resolve that decision.

---

## 3. Stakeholders and System Users

The following are functional roles for requirements and verification. No names, organizations or operational appointments are assumed.

| Stakeholder / user | Responsibility in the project | Confirmation status |
|---|---|---|
| Project Owner | Approves scope, engineering assumptions, model changes, requirements, releases and human approval gates | Documented approval authority in `AGENTS.md` and `PROJECT-ROADMAP.md` |
| Developer / Maintainer (including AI coding agent) | Implements, documents and tests the approved V1 scope | Documented working role in `AGENTS.md` |
| Simulation Analyst / User | Prepares approved input data and configuration, runs optimization and reviews results | Proposed role — pending owner confirmation |
| Verification Reviewer | Checks model constraints, energy balance, solver evidence and reports | Proposed role — pending owner confirmation |
| Report / Dashboard Reader | Consumes documented outputs and visualizations for analysis and presentation | Proposed role — pending owner confirmation |

No actual building operator, utility representative, tenant or external stakeholder is assumed without project owner confirmation.

---

## 4. Requirement Conventions

### 4.1 Identifiers

| Prefix | Category |
|---|---|
| `FR-###` | Functional requirement |
| `NFR-###` | Non-functional requirement |
| `ASM-###` | Assumption or open item requiring confirmation |

### 4.2 Priority values

| Priority | Meaning |
|---|---|
| `Must` | Required for the approved phase/scope and acceptance criteria |
| `Should` | Expected for the project unless explicitly deferred with owner approval |
| `Could` | Optional or conditional improvement requiring approval before implementation |

### 4.3 Status values

| Status | Meaning |
|---|---|
| `Proposed` | Drafted for Phase 02 review; not yet approved |
| `Approved` | Accepted by the project owner |
| `Deferred` | Postponed with documented approval |
| `Superseded` | Replaced by a documented requirement decision |
| `Rejected` | Not included in the project scope |

All Phase 02 requirements were approved by the project owner on 2026-12-24. The `Proposed` status remains available for future requirement changes.

### 4.4 Verification method conventions

- **Document review:** review against source specification and approval gates.
- **Automated test:** unit, validation, integration, constraint, scenario or regression test in a later phase.
- **Model verification:** post-solve independent checks of energy balance, PV allocation, SOC, limits and terminal SOC.
- **Solver test:** status, termination, infeasibility, unboundedness, unavailable solver and runtime checks.
- **Export check:** schema, filename, metadata and daily-summary checks.
- **Scenario/sensitivity run:** reproducible comparison runs using documented datasets and assumptions.
- **Dashboard review:** verification of data source, labels, units and not-applicable handling.

---

## 5. Requirement Summary

| Category | Register | Main source sections |
|---|---|---|
| Functional requirements | `docs/functional-requirements.md` (`FR-001` to `FR-040`) | Roadmap Phases 06–14; `docs/04`; `docs/05` |
| Non-functional requirements | `docs/non-functional-requirements.md` (`NFR-001` to `NFR-023`) | `AGENTS.md`; Roadmap Phases 08–20; `docs/04`; `docs/05` |
| Assumptions and open items | `docs/requirements.md` §7 (`ASM-001` to `ASM-012`) | `docs/decision-log.md`; model and dataset specifications |

Every functional and non-functional requirement in the registers includes a unique ID, description, priority, verification method and status.

---

## 6. Traceability Matrix

| Project area | Functional requirements | Non-functional requirements | Source |
|---|---|---|---|
| CSV input and timestamp validation | FR-001, FR-002, FR-004, FR-009 | NFR-005, NFR-006 | `docs/05` §3, §6; `AGENTS.md` §6 |
| YAML configuration and validation | FR-003, FR-005, FR-006, FR-007, FR-010 | NFR-005, NFR-008, NFR-016 | `docs/05` §5, §6; decision D-04/D-05/D-06 |
| Dataset provenance and synthetic data | FR-008 | NFR-006, NFR-010 | `docs/05` §7; `AGENTS.md` §6.2 |
| Offline hourly model and balance constraints | FR-013, FR-014, FR-015, FR-016, FR-017, FR-018, FR-019, FR-020, FR-021 | NFR-001, NFR-002, NFR-003, NFR-004 | `docs/04` §5–§8; decision D-07/D-08/D-09 |
| Terminal SOC, battery disabled and tolerances | FR-007, FR-011, FR-022, FR-023, FR-024 | NFR-002, NFR-004, NFR-021 | `docs/04` §5.3, §7.2, §8.11, §8.12, §12; decision D-04/D-05/D-06 |
| Solver execution and failure handling | FR-025, FR-026, FR-027, FR-028 | NFR-001, NFR-004, NFR-008, NFR-009, NFR-016, NFR-018 | `docs/04` §9; `AGENTS.md` §9 |
| Results processing, export and summary | FR-029, FR-030, FR-031, FR-032, FR-033, FR-034 | NFR-005, NFR-007, NFR-010, NFR-021 | `docs/05` §8, §9; decision D-03/D-06 |
| Verification and constraint checks | FR-035 | NFR-001, NFR-002, NFR-003, NFR-004, NFR-014, NFR-015 | `docs/04` §12; Roadmap Phase 11 |
| Scenario and sensitivity analysis | FR-036, FR-037 | NFR-007, NFR-010, NFR-018 | Roadmap Phases 12–13; `docs/05` §10 |
| Dashboard and visual reporting | FR-038 | NFR-017, NFR-020, NFR-021 | Roadmap Phases 14–15; decision D-06 |
| Offline boundary and scope change control | FR-039, FR-040 | NFR-017, NFR-022, NFR-023 | `AGENTS.md` §4, §16; `docs/scope-and-exclusions.md`; Roadmap Phase 19–20 |

---

## 7. Assumptions and Open Approval Items

The following items are not approved engineering specifications. They are recorded so later phases do not silently resolve them.

| ID | Assumption / open item | Status | Source / decision |
|---|---|---|---|
| ASM-001 | All power variables are modeled at a common AC bus as a temporary mathematical modeling assumption; it is not a verified physical topology. | Pending Engineering Validation | `docs/04` §3; D-08 / INV-07 |
| ASM-002 | Current battery charging formulation is Solar Allocation Charging, an accounting allocation of available PV to battery charging. It does not physically trace electrons or guarantee charging only from PV surplus; grid import may serve building load while PV is allocated to charging. "Solar-only charging" describes the current allocation constraint, not verified physical topology or guaranteed solar-surplus strategy. Comparison with Solar Surplus Charging is required in Phase 05 before selecting the final V1 policy or changing any formula. | Pending Engineering Validation | `docs/04` §8.3; D-07 / INV-06 |
| ASM-003 | Terminal SOC schema is provisional; no engineering values are fixed. Values must be supplied by approved configuration. | Provisional | `docs/04` §8.11; `docs/05` §5.1–§5.2; D-04 / INV-03 |
| ASM-004 | ε (RM), τ (kW) and solver feasibility tolerance are separate; no numeric values or hidden defaults are fixed. Stage 2 is blocked without ε and validation cannot pass without τ. | Provisional | `docs/04` §7.2, §12; `docs/05` §5.2; D-05 / INV-04 |
| ASM-005 | Disabled-battery behavior is provisional: zero flows, null SOC/SOC%, no terminal SOC constraint; reports/dashboard must not show SOC 0. | Provisional | `docs/04` §8.12; `docs/05` §5.2, §8; D-06 / INV-05 |
| ASM-006 | Degradation cost uses AC-side throughput basis; zero cost is for initial technical tests only and non-zero calibration is pending. | Provisional | `docs/04` §5.3, §7.1; D-09 / INV-08 |
| ASM-007 | Illustrative values in specifications are synthetic/development values only, not actual building or equipment specifications. Actual data and equipment specifications require project owner approval. | Open — requires approval before use | `AGENTS.md` §2.2, §6.3; Roadmap §3.2 |
| ASM-008 | Physical topology, AC/DC measurement boundaries, inverter ratings, battery power boundary and efficiency scope are unverified. | Pending Engineering Validation | `docs/04` §3, §8.9–§8.10, §15; D-08 / INV-07 |
| ASM-009 | Actual electricity tariff, demand charges and other billing components are not verified; V1 uses an energy-only hourly tariff and rejects negative tariffs. | Open — requires verified tariff data before real-data use | `docs/04` §5.3; `docs/05` §6.4; D-11 / INV-10 |
| ASM-010 | Python dependencies, pinned versions, `.gitignore` and HiGHS installation are planned for later phases; no dependency is installed in Phase 02. | Planned for Later Phase | D-16 / INV-14 |
| ASM-011 | Stakeholders listed in §3 are accepted functional role descriptions; no actual individuals, operational appointments or organizations are assumed. | Approved as functional role descriptions | Phase 02 approval (2026-12-24) |
| ASM-012 | Six additional synthetic profiles are accepted as Phase 06 planning only; no dataset has been generated and all final synthetic profiles must be clearly labelled and documented. | Approved planning item — datasets not yet generated | D-15 / INV-15; Roadmap Phase 06 |

---

## 8. Remaining Confirmation Items

Phase 02 deliverables were accepted by the project owner on 2026-12-24. The following matters remain subject to later-phase validation or confirmation:

1. Confirm operational stakeholder appointments as needed; the roles in §3 are approved functional role descriptions, not named appointments.
2. Confirm the treatment of ASM-001 to ASM-012 as they reach their dependent phases; none may be converted into an engineering specification without the required approval.
3. Confirm requirement changes or new scope through the change-control process in `docs/scope-and-exclusions.md`.

---

## 9. Approval Status

**Status:** Approved by project owner on 2026-12-24.

The Phase 02 requirement framework and registers are accepted as the basis for Phase 03 and later phases. Approved requirements that depend on Provisional or Pending Engineering Validation items remain subject to those recorded dependencies.
