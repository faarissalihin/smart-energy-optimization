# Project Status

**Last updated:** 2026-12-24  
**Current phase:** Phase 02 — Requirements and Scope Definition (Pending Review; Phase 03 not started)  
**Assessment document:** `docs/project-inventory.md`  
**Decision log:** `docs/decision-log.md`

---

## 1. Phase Status Table

| Phase | Name | Status | Completion | Notes |
|---|---|---|---:|---|
| 01 | Project Discovery | Completed | 100% | Inventory, status and decision log created; documentation alignment completed; accepted by project owner 2026-12-24 |
| 02 | Requirements | Pending Review | 100% | Requirements and scope documents created; awaiting project owner approval; Phase 03 not started |
| 03 | System Architecture | Not Started | 0% | |
| 04 | Building Illustration | Not Started | 0% | Reference sketch retained as reference only; not an engineering drawing |
| 05 | Mathematical Model Review | Not Started | 0% | Includes comparison of Solar Allocation Charging vs Solar Surplus Charging |
| 06 | Dataset Preparation | Not Started | 0% | Six additional synthetic profiles accepted as planning only; no datasets generated |
| 07 | Data Loader and Validator | Not Started | 0% | Owner confirmed no implementation outside known repository; D-12/INV-11 closed. Phase 02–06 precede Phase 07 |
| 08 | Optimization Engine | Not Started | 0% | |
| 09 | Solver Integration | Not Started | 0% | |
| 10 | Results Processing | Not Started | 0% | Timestamped output filenames `_YYYYMMDD_HHMMSS_<run_id>` approved; CSV/JSON share run_id |
| 11 | Model Verification | Not Started | 0% | |
| 12 | Scenario Comparison | Not Started | 0% | |
| 13 | Sensitivity Analysis | Not Started | 0% | |
| 14 | Dashboard | Not Started | 0% | |
| 15 | Technical Diagrams | Not Started | 0% | |
| 16 | Automated Testing | Not Started | 0% | |
| 17 | Performance Testing | Not Started | 0% | |
| 18 | V2 Architecture | Not Started | 0% | |
| 19 | Deployment and User Guide | Not Started | 0% | |
| 20 | Final Review and Publication | Not Started | 0% | |

Status values follow the roadmap: Not Started, In Progress, Pending Review, Blocked, Completed, Deferred.

---

## 2. Phase 01 Completion Report

> **Historical record:** This section records the initial Phase 01 report as issued. Follow-up decisions in §3 and `docs/decision-log.md` supersede the outstanding approval items where applicable.

**Phase Number:** 01  
**Phase Name:** Project Discovery and Repository Assessment  
**Status:** Completed — accepted by project owner on 2026-12-24

### 1. Work Completed

- Read `AGENTS.md`, `PROJECT-ROADMAP.md`, `docs/04-optimization-model.md` and `docs/05-input-dataset-specification.md`.
- Inspected all existing directories and files, including hidden Git metadata and the reference image.
- Inspected Git status, tracked files, branch, remote and history without changing Git state.
- Identified existing documentation, empty placeholders, missing source code, missing tests, missing datasets, missing configuration content and missing dependency files.
- Documented conflicts and gaps between roadmap, model, dataset specification, README and reference image.
- Assessed model/data implementability and identified conditional requirements before later phases.
- Created `docs/project-inventory.md` and populated `docs/project-status.md`.
- Did not build an optimization engine, modify formulas, create source code, or delete/replace existing files.

### 2. Files Created

| File | Purpose |
|---|---|
| `docs/project-inventory.md` | Phase 01 artifact inventory, Git state, conflict register and implementability assessment |
| `docs/project-status.md` | Project status table, Phase 01 completion report and development checklist (was empty 1-byte placeholder) |

### 3. Files Modified

None. Existing documentation, README, reference image and empty configuration placeholder were preserved unchanged.

### 4. Tests Executed

No automated tests exist in the repository and no test suite was executed. Inspection commands only:

- Directory/file inventory (`find`)
- Git inspection (`git status`, `git log`, `git ls-files`, `git branch`, `git remote`)
- Environment inspection (`python3 --version`, module availability checks, `command -v highs`)

### 5. Test Results

- Passed: 0
- Failed: 0
- Skipped: 0
- Not applicable: documentation-only Phase 01; no tests exist yet

Environment findings: Python 3.12.3 and PyYAML available; Pyomo, pytest, pandas and HiGHS executable not found.

### 6. Technical Decisions

- Preserved all existing files; treated `docs/project-status.md` as an empty placeholder permitted by Phase 01 instructions.
- Recorded conflicts rather than silently choosing interpretations.
- Used dataset specification paths as the observed repository convention for the inventory, while flagging the roadmap path conflict for human decision (INV-01).
- Initially flagged Phase 07 status as Not Started based on repository contents; after follow-up branch inspection and project owner confirmation that no implementation exists outside the known repository, Phase 07 status is confirmed as Not Started and D-12/INV-11 is closed (see §3 and `docs/decision-log.md`).
- Phase 01 was initially left in **Pending Review** until human approval; project owner accepted Phase 01 as completed on 2026-12-24 (see §3).

### 7. Assumptions

- The empty `config/system_config.yaml` and `docs/project-status.md` files contained no user work to preserve (verified as 1-byte newline files).
- No implementation exists outside the inspected repository (confirmed by the project owner; see `docs/decision-log.md` D-12/INV-11).
- The reference image is reference material only, not an approved Phase 04 deliverable.

### 8. Outstanding Issues

- 15 documented items (INV-01 to INV-15) in `docs/project-inventory.md` §5.2. Their follow-up decision statuses are recorded in `docs/decision-log.md`; items with non-Approved statuses remain unresolved.
- Phase 07 status issue closed: project owner confirmed no implementation outside the known repository; Phase 07 is Not Started and D-12/INV-11 is closed.

### 9. Human Approval Required

- Phase 01 assessment accepted by project owner on 2026-12-24. (Phase 07 confirmation was obtained from the project owner; see D-12.)
- Decide high-severity conflict resolutions before Phases 06/07/08:
  - INV-01: canonical config/data/input/synthetic directory paths.
  - INV-02: canonical output filenames.
  - INV-03: terminal SOC configuration keys for `minimum`/`target` policies.
  - INV-04: separate documented numerical tolerances and units (ε for cost, τ for balance).
  - INV-05: disabled-battery formulation.
  - INV-06/INV-07: solar-only charging interpretation and inverter/measurement topology.
- Confirm whether to proceed to Phase 02.

### 10. Recommended Next Phase

**Phase 02 — Requirements and Scope Definition**, after project owner approval. Phase 02 deliverables have now been created and are **Pending Review** (see §4); Phase 03 has not started. The Phase 02 deliverables capture the scope and confirmation decisions needed for Phase 03/05/06; no optimization code should begin before Phase 05 approval.

---

## 3. Follow-up Decision Log and Documentation Alignment (2026-12-24)

Work completed in this follow-up:

- Created `docs/decision-log.md` recording all decisions with statuses Approved, Provisional, Pending Engineering Validation, Pending Owner Confirmation and Planned for Later Phase.
- Aligned `PROJECT-ROADMAP.md`, `AGENTS.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/project-status.md`, `README.md` and `docs/project-inventory.md` with the approved/provisional decisions.
- Applied official directory/config/output naming decisions:
  - `config/`, `data/input/`, `data/synthetic/`, `data/output/`
  - `config/system_config.example.yaml` (example) and `config/system_config.yaml` (local)
  - `_YYYYMMDD_HHMMSS_<run_id>` output naming suffix; CSV and JSON from one simulation share `run_id`
- Documented terminal SOC schema, separated tolerances ε (RM), τ (kW) and solver tolerance without numeric values (Stage 2 blocked without ε; validation not passed without τ; no hidden defaults), disabled-battery behavior (zero flows, null SOC/SOC%, no terminal SOC constraint, never reported as 0% SOC), temporary AC bus assumption, AC-side degradation throughput basis, negative-tariff rejection, README V2 scope wording and reference-sketch restrictions.
- Recorded Solar Allocation Charging vs Solar Surplus Charging comparison as a Phase 05 requirement without changing mathematical formulas.
- Inspected branches/remotes for INV-11: only local `main` and remote-tracking `origin/main` at commit `4dd6e38`; remote has only `refs/heads/main`, no tags/stashes/other worktrees; `src/` and `tests/` empty. The project owner confirmed no implementation exists outside the known repository; Phase 07 status is set to **Not Started, 0%** and D-12/INV-11 is closed. Phase 07 is not started now; Phase 02–06 precede it.
- At the time of that follow-up, Phase 02 had not started; no code, datasets, dependencies or Git commit/push were created or performed during that follow-up.

Files created in this follow-up: `docs/decision-log.md`.

Files modified in this follow-up: `PROJECT-ROADMAP.md`, `AGENTS.md`, `README.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/project-status.md`, `docs/project-inventory.md`.

Tests executed: none (documentation-only changes; no automated tests exist). Test results: 0 passed, 0 failed, 0 skipped (not applicable).

Remaining pending decisions are listed in `docs/decision-log.md` §4. **Project owner acceptance:** Phase 01 is **Completed** (accepted 2026-12-24). Phase 02 is **Pending Review — awaiting approval** (see §4). Phase 03 has not started.

---

## 4. Phase 02 Completion Report

**Phase Number:** 02  
**Phase Name:** Requirements and Scope Definition  
**Status:** Pending Review — awaiting project owner approval

### 1. Work Completed

- Reviewed `PROJECT-ROADMAP.md`, `AGENTS.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/decision-log.md`, `docs/project-status.md` and `docs/project-inventory.md`.
- Created the V1 requirements framework, stakeholder role list, requirement conventions and traceability matrix.
- Created functional requirement register `FR-001` to `FR-040` with unique ID, description, priority, verification method, status and source.
- Created non-functional requirement register `NFR-001` to `NFR-023` with unique ID, description, priority, verification method, status and source.
- Created V1 scope and exclusions document covering objectives, in-scope components, exclusions, V2/future capabilities, approval boundaries and change control.
- Recorded open assumptions `ASM-001` to `ASM-012` with links to the decision log and no invented engineering values.
- Did not start Phase 03, create code, generate datasets, modify formulas, install dependencies or perform Git commit/push.

### 2. Files Created

| File | Purpose |
|---|---|
| `docs/requirements.md` | Requirement framework, stakeholders, conventions, traceability matrix and assumptions |
| `docs/functional-requirements.md` | Functional requirement register FR-001 to FR-040 |
| `docs/non-functional-requirements.md` | Non-functional requirement register NFR-001 to NFR-023 |
| `docs/scope-and-exclusions.md` | V1 scope, exclusions, V2/future capabilities and scope change control |

### 3. Files Modified

- `docs/project-status.md` — Phase 02 status, completion report and checklist.
- `PROJECT-ROADMAP.md` — status table updated for Phase 02 Pending Review.
- `docs/decision-log.md` — Phase 02 status note updated to Pending Review.
- `docs/project-inventory.md` — Phase 02 completion reference updated.

### 4. Tests Executed

No automated tests exist in the repository and none were executed. Documentation consistency checks were performed against the source documents; no code or dataset tests apply to Phase 02.

### 5. Test Results

- Passed: 0
- Failed: 0
- Skipped: 0
- Not applicable: documentation-only Phase 02

### 6. Technical Decisions

- Adopted requirement IDs `FR-###`, `NFR-###`, `ASM-###`.
- Adopted priority values `Must`, `Should`, `Could`; status values `Proposed`, `Approved`, `Deferred`, `Superseded`, `Rejected`.
- Marked all Phase 02 requirements `Proposed` pending project owner approval.
- Listed stakeholders as functional roles pending owner confirmation; no actual individuals or organizations assumed.
- Kept provisional/pending engineering matters as assumptions linked to `docs/decision-log.md`; no hidden defaults or engineering values introduced.
- Distinguished core V1 energy scope from excluded V2/future capabilities.

### 7. Assumptions

- No actual building consumption, generation, equipment, tariff, topology, savings or payback data are established.
- Illustrative/synthetic values remain illustrative only.
- Stakeholder roles are proposed functional descriptions awaiting owner confirmation.
- Existing provisional decisions (ASM-001 to ASM-006, ASM-008 to ASM-010) remain unresolved as recorded.

### 8. Outstanding Issues

- All requirements are `Proposed` until owner approval.
- ASM-001 to ASM-012 remain open/provisional/pending as recorded in `docs/requirements.md` §7 and `docs/decision-log.md`.
- No automated verification exists until later implementation phases; requirements map verification to those phases.

### 9. Human Approval Required

- Approve `docs/requirements.md`, `docs/functional-requirements.md`, `docs/non-functional-requirements.md` and `docs/scope-and-exclusions.md`.
- Confirm stakeholder roles, priority/status vocabulary, requirement completeness and treatment of ASM-001 to ASM-012.
- Approve starting Phase 03 — Energy System Architecture only after Phase 02 acceptance.

### 10. Recommended Next Phase

**Phase 03 — Energy System Architecture**, after project owner approval of Phase 02. Phase 03 depends on the V1 scope and requirements and must remain consistent with the V1 mathematical model; no Phase 03 work has started.

---

## 5. Development Checklist

### Phase 01 — Completed Deliverables (accepted 2026-12-24)

- [x] Inspect complete project directory
- [x] Read all existing Markdown documentation
- [x] Identify existing Python source files (none)
- [x] Identify sample datasets and configuration files (none populated)
- [x] Identify existing diagrams and images (reference JPEG only)
- [x] Inspect `requirements.txt` (missing)
- [x] Identify incomplete or inconsistent implementation (none exists; placeholders identified)
- [x] Produce artifact inventory (`docs/project-inventory.md`)
- [x] Identify missing project components
- [x] Report conflicts between existing files and roadmap
- [x] Preserve existing work; no source code modified
- [x] Create decision log and align documentation with approved/provisional decisions
- [x] Human approval of Phase 01 report and follow-up alignment (accepted 2026-12-24)
- [x] Confirm Phase 07 implementation status (INV-11); project owner confirmed no implementation outside known repository; status set to Not Started, D-12 closed
- [x] Project owner approved start of Phase 02
- [ ] Project owner approval of Phase 02 deliverables

### Phase 02 — Deliverables (created; pending approval)

- [x] `docs/requirements.md` created
- [x] `docs/functional-requirements.md` created (`FR-001` to `FR-040`)
- [x] `docs/non-functional-requirements.md` created (`NFR-001` to `NFR-023`)
- [x] `docs/scope-and-exclusions.md` created
- [ ] Project owner approval of Phase 02 deliverables
- [ ] Project owner approval to start Phase 03

### Future Phase Deliverables (not started)

- [ ] Phase 03 — Architecture and energy-flow Mermaid diagrams
- [ ] Phase 04 — Approved conceptual illustration and notes
- [ ] Phase 05 — Mathematical model review and approved assumptions
- [ ] Phase 06 — Synthetic datasets, effective YAML config and assumptions
- [ ] Phase 07 — Data loader, validator and tests
- [ ] Phase 08 — Optimization model and engine documentation
- [ ] Phase 09 — HiGHS solver integration and documentation
- [ ] Phase 10 — Result processing, export and outputs
- [ ] Phase 11 — Model verification and constraints tests
- [ ] Phase 12 — Baseline and scenario comparison
- [ ] Phase 13 — Sensitivity analysis
- [ ] Phase 14 — Dashboard
- [ ] Phase 15 — Technical diagrams and visuals
- [ ] Phase 16 — Automated testing and QA
- [ ] Phase 17 — Performance and reliability testing
- [ ] Phase 18 — V2 architecture and future expansion
- [ ] Phase 19 — Deployment, reproducibility and user guide
- [ ] Phase 20 — Final review and GitHub publication
