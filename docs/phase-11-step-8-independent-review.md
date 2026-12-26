# Phase 11 — Step 8 Independent Review of OD-3 Calibration Protocol

**Document:** `docs/phase-11-step-8-independent-review.md`\
**Phase:** 11 — Energy Balance and Model Verification (independent review of Step 7 OD-3 calibration protocol)\
**Date:** 2026-12-26\
**Mode:** Documentation-only independent review; no source, test, configuration, dataset, output or decision changes\
**Final recommendation:** **`READY_AFTER_REMEDIATION`**\
**Review subject:** `docs/phase-11-od3-calibration-protocol.md`

---

## 1. Review Scope and Methodology

This review independently assessed whether `docs/phase-11-od3-calibration-protocol.md` is mathematically sound, dimensionally consistent, evidence-based, governable and rigorous enough to guide future OD-3 calibration without prematurely assigning tolerance values or misrepresenting available evidence.

Review scope:

- all four OD-3 target definitions, units, check mappings and formulas;
- uncertainty separation across solver, floating-point/decimal, measurement, input-data/timestamp and model/physical-system sources;
- all 12 evidence-matrix items and their claims about current repository evidence versus evidence to collect later;
- real-building data requirements and required/optional field distinctions;
- the 11-step future calibration methodology;
- the six-state owner approval model and Phase 11 acceptance gate;
- consistency with `docs/phase-11-verification-design.md`, `docs/phase-11-final-technical-review.md`, `docs/phase-11-step-6g-final-independent-review.md`, `docs/phase-11-implementation-report.md`, `docs/model-verification-report.md`, `docs/solver-configuration.md`, `docs/sample-data-assumptions.md`, `docs/05-input-dataset-specification.md`, and `config/system_config.example.yaml`.

Methodology:

1. Read the complete protocol, related Phase 11 design/review/implementation reports and solver/configuration documentation.
2. Cross-checked formulas, units and tolerance-key mappings against `src/optimization/model_verification.py` (`_CHECK_SPECS`, `_evaluate_checks`, `_cost_component_reference_check`, `_check_output_reconciliation`) and `src/optimization/optimization_model.py`/`solver.py`.
3. Checked evidence-availability statements against actual test files, `data/synthetic/`, `data/input/` and configuration.
4. Checked governance/acceptance claims against the approved design and current project state.
5. No code, tests, configuration, datasets, outputs or existing decisions were modified; no calibration or test execution was performed in this documentation-only review. The existing test result (141 tests passing per Step 6G) is referenced only as repository context, not re-run or used as proof of calibration.

---

## 2. Findings Summary

| Severity | Finding | Short description |
|---|---|---|
| **BLOCKING** | None | No blocking mathematical, dimensional or owner-decision contradiction found. Protocol correctly defers all numeric values and preserves OD-1/OD-2/OD-3 status. |
| **MEDIUM-01** | Model assumptions and physical-system uncertainty are not explicitly separated or operationally handled | Protocol covers solver, floating-point and measurement uncertainty, but lacks a dedicated treatment of model-structure/physical-system assumptions (common AC bus, no export/grid charging, AC-side degradation basis, constant efficiencies, unmodeled losses/weather/aging, topology/inverter/meter boundary, billing scope) and how they must be validated or explicitly excluded from tolerance absorption. |
| **MEDIUM-02** | Cross-document contradiction on synthetic calibration records | `docs/phase-11-verification-design.md` §7.6.2–§7.6.3 still says calibration records are collected across existing synthetic profiles/configurations with dataset type `(synthetic)`, while the protocol §3/§9 correctly states synthetic data are software-test evidence only and real-building data is required for production calibration. Needs explicit reconciliation. |
| **MEDIUM-03** | Evidence matrix overstates/incorrectly cites current repository evidence | Item 3 claims real-HiGHS software tests cover solar deficit and TOU scenarios; current Phase 11 tests only use `daily_input.csv`, `scenario_solar_surplus.csv` and `scenario_battery_disabled.csv` (no deficit/TOU tests). Item 1 cites “Python/package records in docs/requirements” whereas verified versions are recorded in `docs/solver-configuration.md` (and `docs/requirements.md` only defers dependency work). |
| **LOW-01** | EA-05 tolerance mapping is incomplete under individual tolerance sections | EA-05 uses kW, state kWh, aggregate kWh and RM thresholds for its processed-field comparisons, but is listed as a check under RM (§2.4) and only mentioned in a note there; §2.1–§2.3 check lists omit EA-05. Add explicit EA-05 mapping/note under each relevant tolerance section. |
| **LOW-02** | Combined residual rules not stated with full precision | For OBJ-01/02 the maximum is `max(max interval diff, summary diff)`; for OBJ-03 with processed results it is `max(|Z-stage1.objective|, |Z-processed_total|)`; EA-01 uses `max(load residual, PV residual)`. Protocol lists the component expressions but not the explicit combination/maximum rule; clarify to prevent misreading during residual statistics/calibration. |
| **LOW-03** | Evidence matrix lacks explicit evidence-level classification | Protocol asks whether each item is software-level, solver-level, measurement-level or engineering-level, but the matrix has no explicit level column/tag; levels are only implicit in row prose. Add an explicit classification column. |
| **LOW-04** | Input data/timestamp/interval uncertainty treatment is qualitative only | Protocol requires timestamps/timezone/resolution/missing-data controls and mentions timestamp alignment in §6.2, but does not define a quantitative method or decision rule for interval/timezone/resampling uncertainty or for how meter resolution/measurement uncertainty constrains candidate-tolerance detectability. Add method/acceptance rule. |
| **LOW-05** | Calibration residual-capture tooling dependency not explicitly resolved | With all OD-3 keys `null`, `verify_optimization_result` returns `NOT_RUN` and no numeric residuals for tolerance-dependent checks. Protocol §5 step 3 mentions a calibration-only diagnostic configuration/harness but no existing approved residual-capture mechanism/script is identified; §9 “Tooling for independent full-precision residual computation” should state this prerequisite and ensure no production `PASSED` claim from diagnostic values. |
| **LOW-06** | Required/optional wording ambiguity for grid import | §4.1 says grid import is “optional where only scenario inputs are needed, but required as supporting validation…”; clarify as optional supporting evidence for scenario execution, required only when validating metered boundary/tariff/cost behavior. |
| **OBSERVATION-01** | Solver-default values in protocol are metadata, not OD-3 proposals | Protocol mentions verified HiGHS defaults (`1e-7` primal, `1e-6` MIP) and explicitly forbids copying them into τ values; this is consistent with approved solver docs and does not violate the no-numeric-assignment restriction. |
| **OBSERVATION-02** | Governance gate is well formed | Six-state model, explicit owner-decision requirement, fail-closed null behavior, status precedence, Phase 11 acceptance gate and Phase 12 hold are clear and aligned with the design. |

---

## 3. Mathematical and Dimensional Review

### 3.1 `optimization.validation_residual_tolerance_kw`
- Protocol defines unit kW and gives correct check-by-check residuals for `EB-01` (MR-01 full balance including PV-to-battery), `EB-02` simplified diagnostic only when `SC-01` passes, `PV-01`–`PV-04`, `SC-01`/`SC-02`, `NG-01`, `GR-01`/`GR-02`, `BAT-01`/`BAT-02`/`BAT-04`/`BAT-06`, and identifies `SOC-02` as derived via `τ_kWh,interval = τ_kW × Δt`.
- Formulas match implementation:
  - `EB-01`: `pv_to_load + pv_to_battery + grid + discharge - load - charge`;
  - `PV-01`: `pv_to_load + pv_to_battery + pv_curtailed - pv_available`;
  - `PV-02`: `pv_to_load - min(load, pv_available)`;
  - `PV-03`: `max(0, pv_to_battery - max(0, pv_available - load))`;
  - `BAT-01`/`BAT-02` use binary mode `y_t` in the correct direction;
  - `BAT-04` `min(charge, discharge)`, `BAT-06` disabled fixed-zero max absolute flows.
- Correctly excludes `BAT-03` exact binary membership (no dimensionless tolerance), structural/status checks and `SOC-01` exact config validation; correctly notes `EA-05` note is in §2.4 but should also appear under unit-specific sections (LOW-01).
- No unit mixing found; acceptance uses maximum absolute residual/violation `<= τ_kW`.

### 3.2 `optimization.validation_residual_tolerance_kwh`
- Protocol correctly distinguishes:
  - `validation_residual_tolerance_kwh` (`τ_kWh,state`) for `SOC-03` bound violations and `BAT-05` cyclic/minimum/target terminal policy residuals;
  - derived `τ_kWh,interval = τ_kW × Δt` for `SOC-02` per-interval transition only;
  - exact `SOC-02` formula `SOC_t - SOC_{t-1} - η_c Pcharge_t Δt + Pdischarge_t Δt/η_d` [kWh], with `SOC_0 = E0`.
- Approved OD-1 relationship is stated correctly; no new interval kWh config key; no automatic reuse of state tolerance for interval flow; units are consistent (`kW × h = kWh`).
- Battery/operating-scale considerations and terminal policies are included.
- No mapping or formula defect found. EA-05 processed SOC interval/summary state comparisons use the same state key; mapping completeness is covered by LOW-01.

### 3.3 `optimization.validation_residual_tolerance_kwh_aggregate`
- Protocol defines unit kWh and covers `EA-01`–`EA-04` and `OBJ-05` with correct formulas:
  - `EA-01` daily load/PV total comparisons against processed summary;
  - `EA-02` PV allocation total;
  - `EA-03` total electrical energy accounting;
  - `EA-04` daily battery transition `SOC_N - E0 - (η_c E_charge - E_discharge/η_d)`;
  - `OBJ-05` Stage 2 curtailment `sum(pv_curtailed * Δt) - stage2.objective_value` [kWh].
- Correctly states horizon N=24 and Δt=1h current V1, aggregate residuals depend on accumulation/cancellation/solver objective scale, and **no automatic 24× multiplication** is valid; separate calibration and potential split scope for daily totals vs Stage 2 curtailment are required if evidence supports it.
- Correctly states null aggregate → covered checks `NOT_RUN`; `OBJ-05` never uses τ_RM or ε.
- Formula/mapping correct; EA-05 aggregate comparisons should be named consistently (LOW-01); EA-01 combination rule clarification (LOW-02).

### 3.4 `optimization.validation_residual_tolerance_rm`
- Protocol correctly defines RM unit and covers:
  - `OBJ-01` grid cost `tariff * grid_import * Δt` interval and summary `cost_rm.grid_import`;
  - `OBJ-02` degradation cost `C_deg * (charge + discharge) * Δt` (approved AC-side throughput basis) interval and summary `cost_rm.battery_degradation`;
  - `OBJ-03` primary-stage `|Z_primary_calc - stage1.objective_value|` plus optional processed total;
  - `OBJ-04` Stage 2 primary-cost limit violation `max(0, Z2_primary_calc - (Z1_stage1_opt + ε))` checked against τ_RM;
  - `EA-05` summary `cost_rm.total_operating` vs `Z_primary_calc`.
- Correctly separates Stage 2 ε (`stage2_objective_tolerance_rm`, RM) as a constraint relaxation limit in `OBJ-04`, never a verification tolerance; correctly states `OBJ-05` is Stage 2 curtailment kWh and never uses RM/ε; correctly rejects Phase 10 `math.isclose(1e-9)` as a verification policy.
- Correctly distinguishes primary-stage (`OBJ-03`, N/A for two-stage) from Stage 2 (`OBJ-04` cost limit RM, `OBJ-05` curtailment kWh).
- No dimensional or key-confusion defect found. Combined-residual max rule for OBJ-01/02/03 is not explicit (LOW-02); exact calibration evidence for tariff/cost precision and non-zero degradation remains required.

**Mathematical verdict:** No BLOCKING mathematical/dimensional error. The four target definitions are sound and traceable to the implementation/design; LOW-01/LOW-02 clarifications would improve exactness.

---

## 4. Uncertainty-Separation Review

### 4.1 Correctly separated
- **Solver feasibility vs independent verification:** §6.1 clearly separates HiGHS feasibility/integrality settings and `OPTIMAL` status from independent verification tolerances; notes only `primal_feasibility_tolerance`/`mip_feasibility_tolerance` mapping, other defaults, MILP/LP, scaling, repeats, metadata, and forbids copying solver settings/ε into τ.
- **Floating-point/decimal serialization:** §6.3 clearly distinguishes full-precision verification arithmetic from Phase 10 six-decimal `ROUND_HALF_UP` serialization; excludes serialized exports from verification arithmetic and rejects automatic 24× aggregate derivation.
- **Meter accuracy/resolution:** matrix item 9 and §6.2 require meter class/accuracy/resolution/boundary/calibration metadata and warn not to hide measurement/data errors with larger tolerances.
- **Verification residual basis:** §6.2 explicitly states residual computations are against accepted solved-model dispatch/inputs/processed results, not measured building operation unless separately defined/approved; synthetic data not physical validation.
- No place was found where solver numerical tolerance, ε, serialization rounding, or measurement uncertainty is incorrectly substituted for a τ key.

### 4.2 Gaps / insufficient treatment
- **MEDIUM-01 — model assumptions and physical-system uncertainty:** Protocol mentions isolated items (D-08/R-07 topology/inverter limits deferred in §4/§6.2; conceptual sketch not engineering evidence; degradation cost illustrative/D-09; billing exclusions D-MR-07), but does not explicitly enumerate/classify model assumptions and physical-system uncertainties or specify how they are handled in calibration:
  - structural modeling assumptions: common AC bus assumption, no grid export/grid charging, AC-side degradation throughput basis, constant charging/discharging efficiencies, no unmodeled losses/auxiliary loads/weather/temperature/ageing, simplified tariff/billing scope;
  - physical-system uncertainties: actual AC/DC topology, inverter arrangement/ratings, meter locations/boundaries, equipment ratings, battery capacity/SOC estimation, physical degradation, real operating conditions.
  - There is no explicit rule that model/physical mismatch is an engineering validation/assumption issue that must not be silently absorbed into a wider τ, nor an approved-assumption register/gate tied to calibration approval. Add a dedicated subsection/table distinguishing these from solver/measurement uncertainty and specifying validation/owner-approval obligations.
- **LOW-04 — input data/timestamp/interval uncertainty:** §4.1 requires timestamps/timezone/interval/missing-data controls and §6.2 mentions sampling/timestamp alignment, but there is no explicit quantitative method/decision rule for timestamp misalignment, averaging/resampling, interval-boundary tolerance, or missing-data interpolation uncertainty and how it affects candidate threshold detectability/acceptance. Add method/data-quality acceptance criteria.
- **LOW-05 — residual-capture tooling:** Protocol correctly says a calibration-only diagnostic harness/config is needed while production keys remain null, but does not specify the mechanism or note that current production `verify_optimization_result` with null keys exposes no numeric residuals for tolerance-dependent checks; clarify prerequisite and ensure diagnostic values cannot produce production `PASSED`.

---

## 5. Evidence-Matrix Assessment

The 12 evidence items cover the required topics (solver/version; solver settings; representative results; full-precision residual distributions; statistics; power/energy ranges; battery/SOC ranges; interval/time resolution; meter accuracy/resolution; tariff/cost precision; repeated-run stability; boundary/adversarial tests).

### Strengths
- Each row has columns for required evidence, current availability, future collection and applicable tolerance/notes.
- Correctly marks synthetic profiles and unit tests as software-test-only and not production calibration evidence.
- Correctly identifies missing real-building data, meter specs, real tariffs, repeated-run stability and candidate evidence.
- Correctly warns against synthetic-only production evidence and against using successful tests alone for approval.

### Findings
- **MEDIUM-03 — evidence inaccuracies:**
  - Item 3 “Representative optimization dispatch results” says current real-HiGHS software tests cover “Stage 1-only, two-stage, fallback, disabled battery, surplus/deficit, TOU.” Actual Phase 11 tests use only `daily_input.csv`, `scenario_solar_surplus.csv` and `scenario_battery_disabled.csv`; no Phase 11 real-HiGHS tests for `scenario_solar_deficit.csv` or `scenario_tou_tariff.csv` exist (other Phase 07–10 tests use `daily_input.csv`). Mark deficit/TOU as evidence to collect/validate, not current test coverage.
  - Item 1 cites “Python/package records in docs/requirements”; verified versions are documented in `docs/solver-configuration.md` (Python 3.12.3, Pyomo 6.11.0, highspy 1.16.1, numpy 1.26.4, PyYAML 6.0.1); `docs/requirements.md` only records dependency planning. Correct citation.
- **LOW-03 — missing explicit evidence-level labels:** Each matrix item should carry a clear classification such as `software`, `solver`, `measurement`, `engineering`, `software + engineering`, `synthetic/software-only` so reviewers/owner can distinguish evidence categories at a glance. Currently labels are implicit in prose (e.g., item 9 measurement, item 12 software, item 2 solver, item 3/6 real-building engineering) and could be misread.
- **LOW-06 — grid-import wording:** §4.1 row says grid import is “optional where only scenario inputs are needed, but required as supporting validation”; state unambiguously as **optional supporting evidence** for scenario execution and **required only if** validating metered boundary/tariff/cost behavior. Similarly clarify battery power/SOC supporting vs required for enabled-battery calibration metadata.
- **OBSERVATION-01:** Item 2’s references to verified HiGHS defaults (`1e-7`/`1e-6`) are existing solver metadata, explicitly not τ candidates; no violation of the no-numeric-values rule. The protocol does not propose candidate OD-3 values.
- **OBSERVATION-02:** Item 5 percentile example (`p95`/`p99`) and item 11 repeat count are not fixed; specify sample-size/percentile/repeat protocol in the future calibration plan/evidence template to ensure reproducibility (minor planning detail, not a blocker).

---

## 6. Calibration-Methodology Assessment

The 11-step procedure is broadly sound and reproducible:

- Step 1 requires owner authorization, representative validated data, provenance/confidentiality and no silent data alteration.
- Step 2 records software/solver versions, settings and `StageSolveResult` metadata.
- Step 3 covers representative scenarios across workflows/battery policies/operating conditions and explicitly requires a non-production diagnostic configuration/harness while production OD-3 keys remain null and no production `PASSED` claim from diagnostic values.
- Step 4 captures full-precision residuals from approved independent verifier equations and processed results derived from the same accepted solution; excludes serialized rounded values.
- Step 5 separates solver/model numerical residuals, solver-objective reconciliation and processed-output/energy reconciliation; avoids hiding data errors or mixing units.
- Steps 6–8 cover distribution/scale analysis, boundary/mutation testing, candidate value rationale/headroom/detectability and potential split-scope recommendation for aggregate kWh.
- Steps 9–11 cover sensitivity/regression, explicit owner approval and only-then production configuration with post-config change verification.

Assessment:
- The methodology does **not** select tolerances merely because tests pass; it requires evidence, distributions, boundary/mutation tests (complementary, not physical calibration), solver behavior and explicit owner approval. Good.
- Boundary/mutation/adversarial tests are correctly framed as detectability/software evidence, not physical calibration; representative real-building data and measurement/engineering evidence are required for production values. Good.
- Gaps: add model/physical-system uncertainty handling (MEDIUM-01), explicit input/timestamp/interval uncertainty method (LOW-04), explicit residual-capture harness/tooling prerequisite (LOW-05), and clarify combined residual aggregation formulas (LOW-02) and evidence-level classification (LOW-03). Step 3’s “complete evidence package per §3” wording in governance should align with the full methodology/evidence set (see §7 cross-check).

**Verdict:** Methodology is defensible and owner-governed, but should be remediated for the noted uncertainty/evidence precision gaps before owner approval.

---

## 7. Governance and Acceptance-Gate Assessment

### 7.1 Six-state approval model
The six states are clear and unambiguous:

1. **Not available** — no production calibration evidence/candidate; keys `null`; dependent checks `NOT_RUN`.
2. **Evidence collection in progress** — owner-authorized scope/data; evidence collection underway; no candidate; keys `null`.
3. **Candidate proposed** — complete evidence package plus candidate value(s), unit/scope/rationale/headroom/detectability/limitations; no production config change; keys `null`.
4. **Technically reviewed** — independent technical review of protocol/evidence/candidates/boundary/mutation/detectability/reproducibility; findings resolved/accepted; not owner-approved; keys `null`.
5. **Owner approved** — explicit recorded owner decision with exact key values/scope/conditions/date/review triggers; tests/technical review/candidate proposal cannot substitute; production config still not yet updated.
6. **Production configured** — owner-approved values written to authorized config/template/docs; full tests/verification rerun; fail-closed behavior verified; traceability recorded; only then may verification reports evaluate tolerance-dependent checks and potentially return overall `PASSED`.

### 7.2 Gate and precedence confirmation
- No tolerance becomes approved without supporting evidence and recorded owner approval: **confirmed**.
- Missing/null tolerances continue to produce `NOT_RUN` where applicable; no hidden defaults; helpers/derived relationships preserved: **confirmed**.
- Status precedence `FAILED > NOT_RUN > PASSED` with `NOT_APPLICABLE` excluded with reason; eligibility failure never `PASSED`: **confirmed**.
- No verification report may claim overall `PASSED` while required tolerance-dependent checks remain `NOT_RUN`: **confirmed**.
- Phase 11 cannot be accepted while OD-3 remains uncalibrated/unapproved: **confirmed**; Phase 12 unstarted until formal Phase 11 acceptance: **confirmed**.
- Protocol preserves all four keys `null`; no numeric values recommended or assigned: **confirmed**.

### 7.3 Governance observations/findings
- No BLOCKING governance defect.
- **LOW/OBSERVATION:** State “Candidate proposed” requires “Complete evidence package per §3”; §3 is the evidence matrix, while candidate completeness also depends on methodology steps §§5–9 and §7.6 design plan. Clarify that “complete evidence package” means all required evidence items plus methodology/analyses in §§5–9, not merely matrix columns; define evidence archive location/retention/versioning and reviewer independence/approval record template in the future execution protocol. This is a minor planning ambiguity (LOW/OBSERVATION), not an owner-decision conflict.
- **Cross-document consistency:** Governance matches design §§7.6.7 and 13/final recommendation; preserve existing owner decisions without modification. Good.

---

## 8. Cross-Document Consistency Findings

| Finding | Severity | Evidence | Remediation recommendation |
|---|---|---|---|
| **MEDIUM-02** Synthetic calibration-record contradiction | **MEDIUM** | `docs/phase-11-verification-design.md` §7.6.2 requires recording “dataset ID/type (synthetic)” and §7.6.3 says “Collect calibration records across the existing synthetic profiles/configurations (no dataset regeneration required)…”, while protocol §3/§9 states synthetic datasets are software-test evidence only and real-building data is required for production calibration. Design §7.6.6 also expects synthetic boundary fixtures (as test evidence, which is fine), but its §7.6.3 synthetic operating-scale collection is ambiguous against protocol. | Add an explicit reconciliation note/correction to `docs/phase-11-verification-design.md` §7.6.2–§7.6.3 (or a superseding protocol reference) distinguishing synthetic software-validation evidence from real-building production calibration evidence; retain synthetic fixtures only for methodological/boundary validation. Preserve historical OD decisions; do not change OD-1/OD-2/OD-3 status. |
| **LOW-01** EA-05 tolerance mapping placement | **LOW** | Protocol §2.1–§2.3 check lists do not include EA-05; §2.4 note says EA-05 uses kW/state/aggregate/RM tolerances. Design §7.6.1/7.6.4 also lists EA-05 primarily under RM/optional output reconciliation. Implementation EA-05 uses all relevant unit tolerances for processed fields. | Explicitly list EA-05 under each relevant tolerance section (or add a separate EA-05 unit-specific mapping table) stating it is a structural status check using per-unit tolerances with no mixed-unit residual and excluding serialized exports. |
| **OBSERVATION-03** Design §7.6.5/§7.6.6 wording about synthetic calibration | **LOW** | Design §7.6.5 refers to “kW magnitudes up to ~1000 kW synthetic”; §7.6.6 requires synthetic known-dispatch fixtures before recommending values. These are appropriate as software/methodology test evidence but could be read as sufficient calibration evidence without the protocol’s real-data qualification. | Clarify in design or protocol cross-reference that synthetic scale/boundary evidence is necessary methodology/software validation only and never substitutes for real-building production evidence. |
| **OBSERVATION-04** Reference citation in evidence matrix item 1 | **LOW** | Protocol item 1 says “Python/package records in docs/requirements”; actual verified versions are in `docs/solver-configuration.md` (and `requirements.txt`), while `docs/requirements.md` only notes dependency planning. | Correct citation to `docs/solver-configuration.md`/`requirements.txt` and distinguish current pinned versions from per-run records to be collected. |
| **OBSERVATION-05** Protocol §1 “141 automated tests pass (44 Phase 11 tests)” and Step 6G recommendation | **OBSERVATION** | Matches Step 6G review/report; no inconsistency. Design/implementation docs updated consistently to current scope/status. | None; keep synchronized if further documentation changes occur. |
| **MEDIUM-03 / item 3 scenario coverage** | **MEDIUM** | Claims deficit/TOU current real-HiGHS test coverage; actual tests only daily/surplus/disabled in Phase 11. | Correct matrix to distinguish actual tested scenarios from scenarios to collect; do not imply deficit/TOU software evidence exists. |
| **OBSERVATION-06** Design references to OD-3 policy | **OBSERVATION** | Design §7.6.1/§7.2 and protocol align on units, keys, derived interval tolerance, no 24×, ε separation, fail-closed null behavior and acceptance gate. | None required beyond the reconciliation above; preserve OD-1/OD-2/OD-3 history. |

No contradiction was found in units, check IDs, derived `τ_kWh,interval = τ_kW × Δt`, RM-vs-ε separation, Stage 1/Stage 2 objective separation, or governance gate. The main cross-document issue is the synthetic-vs-real-building calibration evidence wording (MEDIUM-02) plus evidence-matrix factual inaccuracies (MEDIUM-03/LOW-08).

---

## 9. Exact Remediation Recommendations

1. **Add explicit model-assumption and physical-system uncertainty treatment (MEDIUM-01):**
   - Add a dedicated subsection/table to `docs/phase-11-od3-calibration-protocol.md` (e.g., §6.4) categorizing:
     - model-structure assumptions (common AC bus, no export/grid charging, AC-side degradation throughput, constant efficiencies, no unmodeled losses/auxiliary/weather/aging, billing scope D-MR-07);
     - physical-system/engineering assumptions (AC/DC topology, inverter ratings/topology D-08/R-07, meter boundaries/calibration, battery capacity/SOC window/efficiency, actual equipment/tariff conditions);
   - state for each how it is verified/approved or remains deferred, and explicitly prohibit absorbing model/physical mismatch into verification tolerances without owner approval; tie physical validation to engineering evidence rather than synthetic tests.
2. **Resolve synthetic-vs-real calibration inconsistency (MEDIUM-02):**
   - Update `docs/phase-11-verification-design.md` §7.6.2–§7.6.3/§7.6.6 wording (without changing owner decisions) to state synthetic profiles/fixtures provide software/methodology/boundary-validation evidence only; production OD-3 calibration requires approved real-building data per protocol §4; clarify dataset metadata/classification accordingly (D-25 classification applies; synthetic is not production evidence).
3. **Correct evidence-matrix claims and citations (MEDIUM-03/LOW-08):**
   - Item 3: replace deficit/TOU current-test claim with actual tested scenarios (`daily_input`, `scenario_solar_surplus`, `scenario_battery_disabled`) and add deficit/TOU to evidence to collect/validate.
   - Item 1: cite `docs/solver-configuration.md`/`requirements.txt` for verified versions; keep per-run collection requirement.
4. **Add explicit evidence-level column/tags (LOW-03)** to the matrix: e.g., `software`, `solver`, `measurement`, `engineering`, or combinations, for all 12 items.
5. **Complete EA-05 tolerance mapping (LOW-01):** add EA-05 to §2.1–§2.3 lists or a consolidated mapping note stating it uses kW/state/aggregate/RM thresholds for processed fields, `unit="status"`, no mixed residual, and excludes serialized exports/non-model metadata.
6. **Clarify combined residual aggregation rules (LOW-02):** explicitly state:
   - OBJ-01/02 `maximum_absolute_residual = max(max interval diff, summary diff)`, both must satisfy `<= τ_RM`;
   - OBJ-03 with processed total: residual = `max(|Z_primary_calc - stage1.objective_value|, |Z_primary_calc - summary.cost_rm.total_operating|)`;
   - EA-01 uses `max(load residual, PV available residual) <= τ_kWh,aggregate`.
7. **Define input/timestamp/interval uncertainty method (LOW-04):** add a decision rule for sampling/averaging/timestamp alignment/resampling/quantization uncertainty, and require verification that meter resolution/data interval uncertainty does not make candidate tolerance non-detectable or hide data errors; document missing-data treatment and data-quality acceptance/rejection before residual collection.
8. **Clarify calibration residual-capture prerequisite (LOW-05):** state that production null OD-3 keys yield `NOT_RUN`/no numeric residuals for dependent checks; identify/authorize a non-production diagnostic residual-capture mechanism (harness/config/script) before collection, require explicit diagnostic labeling, and prohibit production `PASSED` claims from diagnostic tolerance values.
9. **Clarify grid-import required/optional wording (LOW-06)** and define evidence package archive/versioning/reviewer independence/transition record template as minor governance clarifications (LOW/OBSERVATION).

No recommendation assigns, suggests or recommends any numeric tolerance value; all remediation is documentation/process clarification only.

---

## 10. Final Recommendation

**`READY_AFTER_REMEDIATION`**

Rationale:
- The protocol is mathematically and dimensionally correct for all four tolerances, preserves OD-1/OD-2/OD-3 decisions, keeps all values `null`, distinguishes solver/floating-point/measurement uncertainty in large part, and provides a strong evidence matrix, methodology and governance/acceptance gate.
- No BLOCKING defect or owner-decision contradiction was found.
- MEDIUM findings must be remediated before owner protocol approval: explicit model/physical-system uncertainty treatment (MEDIUM-01), reconciliation of the design-document synthetic calibration-record wording with the protocol's real-building requirement (MEDIUM-02), and correction of evidence-matrix inaccuracies/citations (MEDIUM-03). LOW findings (EA-05 mapping, combined residual formulas, evidence-level classification, input/timestamp uncertainty method, residual-capture tooling prerequisite, grid-import wording) should also be addressed in the same revision.
- Synthetic datasets, conceptual sketches and passing tests remain software/engineering-planning context only, not real-building calibration evidence; no numeric value is approved.

Current state explicitly preserved:

- OD-3: NOT_CALIBRATED
- Numeric values: NOT_APPROVED
- Phase 11: NOT_ACCEPTED
- Phase 12: NOT_STARTED

No source, test, configuration, dataset, output or existing owner decision was modified. Only `docs/phase-11-step-8-independent-review.md` was created.
