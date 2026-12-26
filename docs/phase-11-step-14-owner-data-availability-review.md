# Phase 11 — Step 14 Owner Data Availability Review Preparation (Stage A)

**Document:** `docs/phase-11-step-14-owner-data-availability-review.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 14 owner-facing review preparation for Stage A — Availability Confirmation)\
**Date:** 2026-12-26\
**Mode:** Documentation and review-preparation only; no external contact, data acquisition, calibration, solver experiment, residual-capture run or file modification beyond this document\
**Status:** Owner worksheet prepared; **not completed**; all owner-response statuses remain `REQUIRES_CONFIRMATION` until owner/custodian provides evidence/references.

---

## 1. Purpose and Scope

This document prepares an owner-facing data availability review to support **Stage A — Availability Confirmation** under the approved OD-3 calibration protocol (D-27) and the evidence acquisition plan (`docs/phase-11-step-13-evidence-acquisition-plan.md`).

Its purpose is to help the project owner or authorized data custodian determine which operational, metering, tariff and engineering evidence actually exists and is applicable **before** any OD-3 calibration work is considered. It does not collect data, contact departments/external parties, invent custodians/permissions, assign numeric tolerance values, build a residual-capture harness or execute calibration.

**Scope boundaries:**

- Repository evidence is documented in `docs/phase-11-step-12-data-readiness-assessment.md`: all real-building operational/meter/engineering/tariff evidence is absent from the repository; organizational availability is unconfirmed.
- This worksheet is for the owner/custodian to complete with evidence references; creating the worksheet does **not** complete Stage A and does **not** mark any evidence `AVAILABLE`.
- D-27 approval covers the calibration methodology and evidence requirements only; it does not approve numeric values, calibration execution, physical validity, Phase 11 acceptance or Phase 12.

---

## 2. Reference Documents Reviewed

- `docs/phase-11-od3-calibration-protocol.md` — approved OD-3 calibration protocol (methodology, evidence requirements, uncertainty separation, governance, real-building data requirements).
- `docs/phase-11-step-12-data-readiness-assessment.md` — repository evidence inventory and readiness assessment.
- `docs/phase-11-step-13-evidence-acquisition-plan.md` — EV-01 through EV-11 acquisition register, questionnaire, staged strategy, minimum evidence package, risks, owner decision points.
- `docs/decision-log.md` — canonical owner decision register; **D-27** records OD-3 protocol approval (2026-12-26) for methodology/evidence requirements only.
- `docs/phase-11-step-11-owner-approval-record.md` — formal D-27 approval record/scope/exclusions.
- `docs/05-input-dataset-specification.md`, `docs/sample-data-assumptions.md`, `config/system_config.example.yaml` — V1 dataset/time conventions and clear synthetic/illustrative labeling.

---

## 3. Owner Decision Worksheet

### 3.1 Instructions and status definitions

**Completion responsibility:** Project owner or an explicitly authorized data custodian/role completes this worksheet. Do not mark an item `AVAILABLE` unless owner-provided evidence or a verifiable reference is supplied. Do not assume any department, meter, platform, battery/PV installation or document exists. If unavailable/unknown, use the applicable status and explain.

| Status | Meaning |
|---|---|
| `AVAILABLE` | Owner/custodian confirms evidence exists, is available for this project, and supplies evidence/location/reference; authorization status recorded. |
| `PARTIALLY_AVAILABLE` | Some evidence exists/is available, but period, fields, resolution, coverage, documentation or authorization is incomplete; specify gaps. |
| `NOT_AVAILABLE` | Owner/custodian confirms the evidence does not exist/is not held for the applicable system/period. |
| `REQUIRES_CONFIRMATION` | Not yet confirmed by owner/custodian; repository evidence cannot establish availability/validity. **Default worksheet status.** |
| `NOT_APPLICABLE` | Owner/custodian confirms the item does not apply (e.g., no battery installed for battery-specific evidence; no PV if applicable); state basis and do not infer from conceptual sketch. |
| `NOT_AUTHORIZED` | Evidence exists but sharing/use is not authorized (or authorization pending/denied); record restriction and authorized alternative (if any). |

**Current repository finding:** For all EV-01–EV-11, real evidence is `NOT_AVAILABLE` in the repository; synthetic/config/conceptual documents are not real evidence. Worksheet owner status is therefore pre-filled as `REQUIRES_CONFIRMATION` for every item until owner/custodian completes it.

### 3.2 Worksheet Part A — Availability, scope and custody

| Evidence ID | Description | Current repository finding | Owner response: Does evidence exist? (Yes/No/Unknown — details) | Available for this project? (Yes/Partial/No/Unknown) | Custodian or responsible role (owner-confirmed) | Available historical period (start/end, timezone, gaps) | Sampling interval and time convention (if applicable) | Owner status |
|---|---|---|---|---|---|---|---|---|
| EV-01 | Building electrical load data | NOT_AVAILABLE in repo; only synthetic CSV values; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-02 | PV generation and inverter output data | NOT_AVAILABLE in repo; synthetic availability values only; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-03 | Battery charge/discharge and SOC data | NOT_AVAILABLE in repo; conditional on actual installed battery; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-04 | Grid import data | NOT_AVAILABLE in repo; model-solved outputs are not measurements; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-05 | Tariff and billing records | NOT_AVAILABLE in repo; synthetic placeholder tariffs only; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-06 | Meter specifications and calibration certificates | NOT_AVAILABLE in repo; no meter/instrument docs; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-07 | Electrical single-line diagram | NOT_AVAILABLE in repo; architecture/illustration not engineering drawings; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-08 | PV and battery inverter specifications | NOT_AVAILABLE in repo; example `max_ac_output_kw: null` is illustrative not site spec; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-09 | Battery technical specifications | NOT_AVAILABLE in repo; conditional on actual installed battery; illustrative config is not spec; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-10 | Meter boundary and installation information | NOT_AVAILABLE in repo; physical meter locations/boundaries outside verified scope; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |
| EV-11 | Time synchronization and data acquisition system information | NOT_AVAILABLE in repo; V1/synthetic conventions only; no real DAS/time-sync docs; owner confirmation required | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | `REQUIRES_CONFIRMATION` |

### 3.3 Worksheet Part B — Source, identification, authorization, reference and follow-up

| Evidence ID | Measurement source (measured / estimated / calculated; explain) | Meter/equipment identification (where applicable) | Sharing and usage authorization status (authorized / not authorized / pending; by whom/scope) | Evidence location or reference (document/dataset/path/system/contact role only) | Outstanding limitations and follow-up actions |
|---|---|---|---|---|---|
| EV-01 | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-02 | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-03 | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-04 | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-05 | TO BE COMPLETED (tariff/billing source; distinguish actual vs placeholder) | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-06 | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-07 | TO BE COMPLETED (as-built/verified drawing source/approval) | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-08 | TO BE COMPLETED (manufacturer/commissioning vs installed config) | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-09 | TO BE COMPLETED (manufacturer/commissioning vs model assumption) | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-10 | TO BE COMPLETED (boundary/install source) | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |
| EV-11 | TO BE COMPLETED (DAS/clock sync source) | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED | TO BE COMPLETED |

**Worksheet completion fields:** Completed by (role/name): ____________________  Date: __________  Owner/custodian authorization reference: ____________________\
**Evidence attachments/references list:** ________________________________________________________________________________

**Rules for owner completion:**
- Do not mark `AVAILABLE` without a supplied evidence location/reference and owner/custodian confirmation.
- Distinguish **measured**, **estimated/forecast** and **calculated/model-derived** data; model outputs/tests are not measurements.
- For EV-03/EV-09 (battery) and EV-02/EV-08 (PV), confirm installed equipment and applicable scope; use `NOT_APPLICABLE` only with explicit owner/engineering confirmation (not from the conceptual sketch). If battery is confirmed absent, do not require battery measurements; record the no-battery scope decision.
- If authorization is denied/pending, record `NOT_AUTHORIZED` or `REQUIRES_CONFIRMATION` and limitation; do not assume access.
- Record confidentiality/redaction/anonymization requirements and permitted period in limitations/reference fields.

---

## 4. Evidence Applicability Classification

Derived from Step 13 EV-01–EV-11 register and Step 12 readiness assessment. No item is marked available by this classification.

| Evidence ID | Classification | Applicability rationale |
|---|---|---|
| EV-01 Building electrical load data | **Potentially mandatory** for applicable real-scenario model checks | Required building demand input for all real optimization scenarios and kW/state/aggregate/RM residual calibration; absence blocks real-data calibration. |
| EV-02 PV generation and inverter output data | **Conditional on installed PV system and applicable scope** (potentially mandatory if PV installed) | Required for PV/allocation/energy/cost scenarios if PV is installed and in scope; if no PV installed, owner/engineering confirmation of no-PV scope is required—do not fabricate PV data or infer PV from sketch. |
| EV-03 Battery charge/discharge and SOC data | **Conditional on installed/enabled battery** | Required for battery-related state/aggregate/kW/RM checks if battery installed/enabled; **do not require battery measurements if actual building has no battery**; absence of battery must be owner/engineering confirmed. |
| EV-04 Grid import data | **Supporting / conditionally mandatory** | Model optimization inputs are load/PV/tariff (grid import is solved output); measured grid import is optional supporting evidence for scenario execution and required supporting evidence only when validating metered boundary/tariff/cost behavior or measured-operation claims. |
| EV-05 Tariff and billing records | **Potentially mandatory for RM tolerance** (tariff schedule); billing/reconciliation supporting/conditional | Actual tariff/effective-period/rate precision is mandatory for real RM/cost calibration; billing/utility reconciliation supports cost/boundary validation; demand/fixed/tax components are outside V1 unless separately approved (D-MR-07). |
| EV-06 Meter specifications and calibration certificates | **Potentially mandatory for measurement-uncertainty/boundary-dependent calibration** | Needed to establish measurement accuracy/resolution/uncertainty/detectability when measured data are used; missing certificates limit/defer production calibration approval. |
| EV-07 Electrical single-line diagram | **Conditional on engineering/physical-validity scope** (required to verify topology) | Needed to confirm actual installed topology, AC/DC boundaries, meter/path relationships and common AC bus if physical/engineering validity is claimed; architecture/illustration are not SLDs; do not infer from sketch. |
| EV-08 PV and battery inverter specifications | **Conditional on installed PV/battery inverter equipment** | Needed for topology-dependent inverter limits/constraints (PV-04/BAT limits, R-07/D-08) and equipment/efficiency assumptions if applicable; not applicable to absent equipment after confirmation. |
| EV-09 Battery technical specifications | **Conditional on installed/enabled battery** | Required for battery state/limits/efficiency/degradation checks if battery installed; not required if confirmed no battery; example config values are illustrative, not specifications. |
| EV-10 Meter boundary and installation information | **Potentially mandatory for mapping measured streams/boundaries** | Required to map meters to model boundary and interpret measurement uncertainty for measured-data calibration; no meter boundary evidence in repo. |
| EV-11 Time synchronization and data acquisition system information | **Potentially mandatory** for time-series calibration | Required for timestamp/interval/aggregation/clock-sync/timezone/uncertainty validity for all per-interval, state, aggregate and cost residual calibration; no real DAS docs in repo. |

**Supporting/optional contextual evidence (beyond EV-01–EV-11):** measured grid import interval data (supporting unless metered boundary/tariff/cost claims require it), utility bills/reconciliation, weather/irradiance, sub-metering, occupancy/maintenance/degradation/commissioning logs, DAS/time-sync logs (related to EV-11). Optional contextual data (occupancy/calendar, seasonal context, building metadata) may aid interpretation but cannot replace required physical evidence or establish topology/validity.

### 4.1 Review of Step 13 acquisition plan consistency
No material contradiction was found within `docs/phase-11-step-13-evidence-acquisition-plan.md` or with Step 12 findings: the plan consistently marks all real evidence absent from repository/unconfirmed and treats synthetic/conceptual material as non-physical evidence. Two classification nuances are clarified here for owner completion: (a) EV-02/EV-08 (PV/inverter) and EV-03/EV-09 (battery data/specs) are explicitly conditional on actual installed equipment, and battery evidence must not be required if owner/engineering confirms no battery; (b) EV-04 (measured grid import) is optional for scenario execution but conditionally required as supporting boundary/cost evidence, while EV-05 combines potentially mandatory tariff schedule information (for RM calibration) with conditional/supporting billing/reconciliation records. These are applicability clarifications, not changes to the Step 13 acquisition register or D-27.

---

## 5. Decisions Requiring Owner Confirmation

None of the following decisions have been made by the agent; these require explicit owner confirmation/record (via `docs/decision-log.md` where appropriate):

1. **Scope building and operating period:** Which actual building/facility is in scope, and which operating/collection period(s) are permitted and representative? (Do not assume the conceptual sketch/illustration identifies the actual building or installed system.)
2. **Installed energy systems:** Which systems are actually installed and in scope (PV, battery, grid import-only, metering, etc.)? Are PV/battery absent or present? Do not infer from sketch/reference image/example config.
3. **Battery operation:** Is a battery installed/enabled and is battery behavior/operation part of applicable system/calibration scope? If not installed, confirm no-battery scope (`NOT_APPLICABLE` for battery-specific evidence) rather than requiring battery telemetry.
4. **Data access and sharing:** Can real operational data, meter documents, engineering drawings/specs and tariff/billing records be accessed and shared with the project/evidence archive for OD-3 calibration? Under which confidentiality/authorization controls?
5. **Authorized data providers/custodians:** Who is authorized to provide each evidence item and serve as evidence custodian? Do not assume any department/person exists; owner must designate roles/authorized contacts.
6. **Engineering/meter documentation availability and verification:** Can meter specifications/calibration certificates, meter boundary/installation records, single-line diagram, inverter/battery specs and topology confirmation be obtained and verified by qualified engineering roles? Whether D-08/R-07/D-09/D-MR-07 assumptions are to be validated or explicitly retained as limitations.
7. **Anonymization/confidentiality controls:** Whether anonymization/redaction/secure archive/restricted access is required and what data may not be committed to the repository/public documentation.
8. **Proceed/defer decisions:** Based on Stage A responses, whether evidence is sufficient to proceed to Stage B/C or whether calibration/engineering follow-up should be deferred due to missing/unavailable/unauthorized evidence; whether to authorize a future non-production residual-capture harness/evidence plan.

---

## 6. Stage A Entry and Exit Criteria

### Entry criteria for Stage A
- Step 13 evidence acquisition plan and this Step 14 owner worksheet reviewed/issued by project owner.
- D-27 OD-3 protocol approval acknowledged (methodology/evidence requirements only; no calibration/numeric values).
- Owner agrees to request availability confirmation through owner-approved/internal channels; **no data collection, external contact, calibration or harness work authorized by entering Stage A**.
- Worksheet/status definitions and repository readiness findings provided to owner/custodian.

### Exit criteria for Stage A
Stage A is **not complete merely because this worksheet is created**. It is complete only when the owner/custodian has provided sufficient answers and supporting references to establish:

1. **Evidence availability:** For each EV-01–EV-11 (or explicit scope subset), whether evidence exists and is available to the project (`AVAILABLE`/`PARTIALLY_AVAILABLE`/`NOT_AVAILABLE`/`NOT_AUTHORIZED`/`NOT_APPLICABLE` with basis); unconfirmed items remain explicitly `REQUIRES_CONFIRMATION`/unresolved.
2. **Responsible custodians:** Owner-confirmed custodian/responsible role for available/partially available evidence; no invented names/roles.
3. **Access and authorization status:** For each available/partially available item, sharing/use authorization status and confidentiality/redaction/anonymization requirements recorded; pending/denied items marked `REQUIRES_CONFIRMATION`/`NOT_AUTHORIZED`.
4. **Initial suitability of periods and intervals:** Available historical period(s), coverage/gaps and sampling interval/time convention documented sufficiently to assess initial suitability/limitations against V1 hourly/24-interval needs (no full quality acceptance yet; Stage E performs detailed quality assessment).
5. **Applicability/not-applicable scope:** Owner/engineering confirmation of installed PV/battery/equipment scope and which evidence categories are applicable vs `NOT_APPLICABLE`; conceptual sketch/illustration/example config not accepted as proof.
6. **Limitations/follow-ups:** Outstanding limitations, missing evidence, confidentiality restrictions and follow-up actions recorded; owner decision on whether to proceed to Stage B/C or defer recorded.
7. **Owner/custodian completion record:** Worksheet marked completed by authorized owner/custodian with date and references; no item marked `AVAILABLE` without owner-provided evidence/reference. Unconfirmed/unresolved items explicitly remain open.

**Stage A exit does not authorize data extraction/collection or calibration.** Stage B authorization, Stage C engineering/meter docs, Stage D extraction, Stage E quality/provenance, and Stage F readiness review remain separate; all four OD-3 keys remain `null` and no production `PASSED` claim is permitted.

---

## 7. Outstanding Questions and Unresolved Dependencies

Worksheet is **not yet completed**; all EV-01–EV-11 owner statuses default `REQUIRES_CONFIRMATION` and all worksheet response cells are `TO BE COMPLETED`. Outstanding owner questions (from Step 13 questionnaire, restated for Stage A):

1. Does approved evidence exist for EV-01–EV-11, where is it stored, and who owns/maintains/authorizes it?
2. Which actual building and operating/collection period are in scope; is the building/facility confirmed (not assumed from conceptual sketch)?
3. Which energy systems are actually installed (PV? battery? grid import-only? meters?); is battery operation in scope? If battery/PV absent, confirm applicable scope/N/A.
4. What are available historical periods, native sampling intervals, timestamp/timezone/aggregation conventions and clock synchronization for each available data stream?
5. Are streams measured, estimated/forecast or calculated/model-derived; are measured streams independent of the optimization model?
6. What meter/equipment/inverter/battery identifications and specs/certificates/boundaries exist?
7. Is an as-built single-line diagram, inverter/battery topology, AC/DC coupling, meter location map, protection/operational constraints and common AC bus confirmation available? Is engineering verification authorized/possible?
8. What actual tariff/billing records, effective periods, TOU/precision/rounding and demand/fixed/tax charge details exist?
9. What data can be shared/exported in CSV/documented format, and under what authorization/confidentiality/anonymization/retention controls?
10. Does the owner wish to proceed to Stage B/C or defer calibration/engineering follow-up if evidence is missing/unauthorized? Is a future non-production residual-capture harness/evidence plan authorized to be planned?

**Unresolved dependencies:** owner/custodian completion and references; Stage B data-sharing/authorization/custodian decisions; Stage C engineering/meter documentation and D-08/R-07/D-09/D-MR-07 status; Stage D/E data extraction/quality/provenance; future residual-capture harness/pre-collection evidence plan; future owner numeric-value approval; Phase 11 acceptance gate remains unsatisfied until all D-27 requirements met.

---

## 8. Explicit Status Statement

- D-27 OD-3 protocol: **OWNER_APPROVED**
- OD-3 calibration: **NOT_CALIBRATED**
- Numeric tolerances: **NOT_APPROVED**
- Phase 11: **NOT_ACCEPTED**
- Phase 12: **NOT_STARTED**

Stage A owner data availability review worksheet is **prepared but not completed**; no evidence item is marked `AVAILABLE`. No external contact, data acquisition, calibration, solver experiment, residual-capture run, source/test/configuration/dataset change or numeric tolerance approval occurred in Step 14. Only `docs/phase-11-step-14-owner-data-availability-review.md` was created. Do not proceed beyond Step 14 without further owner instruction.
