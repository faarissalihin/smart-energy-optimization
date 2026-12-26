# Phase 11 — Step 13 Owner Data Availability and Evidence Acquisition Plan

**Document:** `docs/phase-11-step-13-evidence-acquisition-plan.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 13 planning for real-building OD-3 calibration evidence acquisition)\
**Date:** 2026-12-26\
**Mode:** Documentation-only planning; no data collection, external contact, calibration, residual-capture harness construction or file modification beyond this plan\
**Basis:** `docs/phase-11-step-12-data-readiness-assessment.md`, `docs/phase-11-od3-calibration-protocol.md`, D-27 owner protocol approval\
**Current repository state:** All real-building operational/meter/engineering/tariff evidence is absent from the repository; organizational availability is unconfirmed and must be established by the project owner/departments.

---

## 1. Acquisition Register

**Notes on roles and custodians:** role/department names below are generic role labels only; no person names, departments, meter IDs, platforms or vendors are assumed to exist. `Evidence custodian` is **TO BE CONFIRMED by the project owner** for every item. Current status uses the Step 12 readiness terms (`AVAILABLE`, `PARTIALLY_AVAILABLE`, `NOT_AVAILABLE`, `REQUIRES_OWNER_CONFIRMATION`). No data collection or department contact is performed in this planning step.

### EV-01 — Building electrical load data

- **Evidence ID:** EV-01
- **Description:** Real-building electrical demand time series for representative operating periods, independent of the optimization model, with meter/source metadata.
- **Required information:** Timestamped building load [kW] at defined AC measurement boundary; timestamp/timezone, sampling interval, interval start/end convention, aggregation/averaging method, units, missing/duplicate/quality flags, period coverage, meter/source identifier; confirmation measurement is measured (not model/synthetic/estimated) or documented estimation method if applicable.
- **Relevant OD-3 tolerance/check IDs:** All four keys via real scenario inputs; primarily `validation_residual_tolerance_kw` (`EB-01`, `EB-02`, `PV-01`–`PV-04`, `SC-01`/`SC-02`, `NG-01`, `GR-01`/`GR-02`, `BAT-01`/`BAT-02`/`BAT-04`/`BAT-06`, derived `SOC-02`), `validation_residual_tolerance_kwh_aggregate` (`EA-01` load total, `EA-02`, `EA-03`), `validation_residual_tolerance_kwh` (scenario battery/SOC behavior), `validation_residual_tolerance_rm` (`OBJ-01`–`OBJ-05` scenario costs/objectives), `EA-05` processed reconciliation.
- **Likely responsible role/department:** Facilities/Energy Management (data owner/user) with Electrical Engineering/Metering role for boundary confirmation; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner (data owner/custodian role).
- **Acquisition method:** Request existing export/file extraction from approved source system/logger/meter repository; obtain data dictionary/extraction log; no direct system access until authorized.
- **Required authorization:** Project-owner data-sharing/confidentiality authorization; source-system owner/access approval; permitted collection period and data-use scope.
- **Confidentiality considerations:** Building operational demand may be sensitive; store in approved secure evidence location, avoid committing raw data/identifiers to GitHub; anonymize/redact if required.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION` for existence/ownership/authorization outside repository. Only synthetic `building_load_kw` columns exist under `data/synthetic/`.
- **Dependencies:** Owner confirmation (Stage A), authorization (Stage B), meter/source metadata (EV-06/EV-10), timebase metadata (EV-11), data-quality/provenance process (Stage E).
- **Acceptance criteria for evidence quality:** Validated timestamp/timezone/interval coverage per V1 (hourly 24-interval day or approved mapping); units/boundary/source documented; no unexplained gaps/duplicates/outliers; quality report and provenance/checksum/retention record; independent measured source verified; sufficiently representative period agreed by owner; no silent fill/transform.

### EV-02 — PV generation and inverter output data

- **Evidence ID:** EV-02
- **Description:** Real PV generation/availability and inverter AC output time series, plus distinction between available PV, used PV and curtailed PV where measured.
- **Required information:** Timestamped PV generation/availability [kW] and inverter AC output [kW]; measurement boundary AC/DC, timestamp/timezone/interval, sampling/averaging, missing/duplicate quality, PV meter/source IDs, installed DC capacity (kWp) and AC rating if available, inverter identifier/model, curtailment/availability records and weather/irradiance data where available.
- **Relevant OD-3 tolerance/check IDs:** All four keys via PV scenario inputs and dispatch; primarily `validation_residual_tolerance_kw` (`PV-01`–`PV-04`, `EB-01`, `SC-01`, `NG-01`), `validation_residual_tolerance_kwh_aggregate` (`EA-01` PV total, `EA-02`, `EA-03`), `validation_residual_tolerance_kwh` (battery/SOC scenarios where PV charges battery), `validation_residual_tolerance_rm` (cost/objective scenarios), `EA-05`.
- **Likely responsible role/department:** Facilities/Energy Management with Electrical Engineering/PV O&M role; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request approved PV/inverter/logger exports and engineering/O&M records; confirm availability vs output/curtailment measurement method; no external access until authorized.
- **Required authorization:** Project-owner data-sharing/confidentiality authorization; PV system owner/operator access approval; engineering documentation release approval.
- **Confidentiality considerations:** Operational generation/equipment identifiers may be sensitive; secure archive; no commit of raw data/site identifiers.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. Synthetic `pv_available_kw` exists in `data/synthetic/` (generated availability, not measured PV); `installed_capacity_kwp: 100`/`input_power_boundary: ac` are illustrative config, not site specs.
- **Dependencies:** Owner confirmation/authorization; PV existence confirmation; EV-06/EV-07/EV-08/EV-10/EV-11; PV topology/meter boundary verification.
- **Acceptance criteria for evidence quality:** Validated timebase/units/boundary, measured source provenance, period coverage/representativeness documented, no unexplained gaps/duplicates, measured availability/output/curtailment definitions documented, meter/instrument metadata available, no substitution of model-generated availability for measured PV, reproducible/checksum archive.

### EV-03 — Battery charge/discharge and SOC data

- **Evidence ID:** EV-03
- **Description:** Real battery charge/discharge power and stored-energy/SOC measurements where a battery is installed, including BMS/meter method and operating ranges.
- **Required information:** Timestamped battery charge and discharge power [kW] or signed power with sign convention; stored energy [kWh] or SOC% with capacity/conversion method; BMS/meter source/IDs, timestamp/timezone/interval, sampling/averaging, SOC measurement method/accuracy/resolution, efficiency/power limits and terminal policy config/records; degradation/throughput records if available.
- **Relevant OD-3 tolerance/check IDs:** `validation_residual_tolerance_kwh` (`SOC-03`, `BAT-05`), derived `SOC-02` via `validation_residual_tolerance_kw`; `validation_residual_tolerance_kw` (`BAT-01`, `BAT-02`, `BAT-04`, `BAT-06`, `EB-01`, `SC-01`); `validation_residual_tolerance_kwh_aggregate` (`EA-04` daily battery transition); `validation_residual_tolerance_rm` (`OBJ-02` degradation cost if applicable); `EA-05` processed SOC fields.
- **Likely responsible role/department:** Facilities/Energy Management with Electrical/Battery O&M or BMS administrator role; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request BMS/EMS/logger exports and battery operating records; confirm whether battery is installed and measured; obtain SOC estimation documentation; no external/system access until authorized.
- **Required authorization:** Project-owner data authorization; BMS/EMS owner access approval; battery/electrical safety/confidentiality approval if applicable.
- **Confidentiality considerations:** Battery operating data/BMS identifiers may be sensitive; secure archive/redaction as needed.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. **Conditional on actual installed battery** (conceptual sketch does not prove battery installation). Example battery values in config are illustrative; no real telemetry/specs.
- **Dependencies:** Owner confirmation of whether battery exists/installed scope; EV-07/EV-08/EV-09/EV-10/EV-11; BMS/SOC method documentation; if no battery, no battery measurement required and no-battery scope confirmed.
- **Acceptance criteria for evidence quality:** Validated timebase/units/sign convention; SOC method/accuracy/resolution documented; measured data independent of model where used; no unexplained gaps/duplicates; measured vs calculated/estimated SOC distinguished; safe/approved data handling; reproducible archive. If no battery installed, owner/engineering confirmation of no battery records and `battery.enabled=false` approved scenario scope.

### EV-04 — Grid import data

- **Evidence ID:** EV-04
- **Description:** Real grid import power/energy measurements at the utility measurement boundary, for supporting boundary/tariff/cost validation (model-solved grid import is not a measurement).
- **Required information:** Timestamped imported power [kW] and/or interval energy [kWh]; utility meter/source ID, boundary/location, timestamp/timezone/interval, sampling/averaging, missing/duplicate quality, voltage/point-of-supply if relevant, import-only/export status; billing reconciliation reference.
- **Relevant OD-3 tolerance/check IDs:** `validation_residual_tolerance_rm` (`OBJ-01`, `OBJ-03`, `OBJ-04`, `EA-05` cost reconciliation via scenario/grid evidence); `validation_residual_tolerance_kwh_aggregate` (`EA-03`/`OBJ-05` scenario energy context); `validation_residual_tolerance_kw` (`EB-01`, `GR-01`, `GR-02`, `SC-02` scenario context); supporting for ALL boundary/cost validation.
- **Likely responsible role/department:** Facilities/Utility Liaison/Finance for metered grid/billing data; Electrical/Metering role for meter boundary; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request utility/meter data export/interval file/bills from approved source; obtain meter identifier/boundary info; no external party contact in this step.
- **Required authorization:** Project-owner authorization; utility/meter data owner approval; finance/billing confidentiality approval; permitted sharing/retention.
- **Confidentiality considerations:** Utility account/meter IDs, billing/consumption data may be confidential; redact/anonymize; secure storage; no commit to repository.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. Synthetic grid values/solved model outputs are not measured grid import.
- **Dependencies:** Owner confirmation/authorization; EV-06/EV-10/EV-11; EV-05 tariff/billing reconciliation; not a required optimization scenario input (grid import is solved output) but required supporting evidence when validating metered boundary/tariff/cost behavior.
- **Acceptance criteria for evidence quality:** Meter boundary/source/period documented; units/resolution/timestamps align or approved mapping; quality report/provenance/checksum; measured vs model output clearly distinguished; reconciliation method to billing/tariff documented where used; no synthetic/model data substituted for measured grid evidence.

### EV-05 — Tariff and billing records

- **Evidence ID:** EV-05
- **Description:** Actual electricity tariff contract/schedule, effective periods, TOU/rate precision, and billing/utility records needed for RM cost calibration.
- **Required information:** Tariff schedule/rate(s) [RM/kWh], effective dates/periods, timezone/local-day alignment, TOU/holiday/season definitions, rate precision/rounding rules, utility/billing period, billing determinants/charges (energy, demand, fixed, taxes/levies, export credits), contract/invoice/statement records, currency/unit conventions; identify any components outside V1 scope (D-MR-07 energy-only grid import + configured degradation cost).
- **Relevant OD-3 tolerance/check IDs:** `validation_residual_tolerance_rm` (`OBJ-01`, `OBJ-03`, `OBJ-04`, `EA-05` cost reconciliation); `validation_residual_tolerance_kwh_aggregate` (`OBJ-05` objective scenario context/tariff input effects); all scenario input/cost precision evidence.
- **Likely responsible role/department:** Finance/Accounts Payable with Facilities/Energy Management and Procurement/Utility Contract owner; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request approved tariff contract/rate schedule/effective-period documentation, sample utility invoices/billing statements, billing determinant data and any interval-to-bill reconciliation; obtain confirmation of precision/rounding conventions.
- **Required authorization:** Project-owner authorization; finance/commercial confidentiality approval; utility contract disclosure approval; personal/account data redaction.
- **Confidentiality considerations:** Contract rates, account numbers, energy spend and billing data may be commercially sensitive; redact identifiers; secure restricted archive; do not commit.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. Synthetic placeholder flat `0.50 RM/kWh` and TOU `0.20–0.85 RM/kWh` are not real tariffs.
- **Dependencies:** Owner confirmation/authorization; EV-04 grid/billing data; EV-06/EV-10 meter boundary; real tariff/billing documentation; potential D-MR-07 scope confirmation if real bill has demand/fixed/tax charges.
- **Acceptance criteria for evidence quality:** Verified source/effective period/currency/rate precision documented; TOU period map unambiguous; billing components identified and classified inside/excluded from V1; billed/interval reconciliation method documented; sensitive data protected; reproducible archived copy; no placeholder/synthetic tariff treated as real.

### EV-06 — Meter specifications and calibration certificates

- **Evidence ID:** EV-06
- **Description:** Meter/instrument documentation for load, PV, battery, grid and any sub-metering: models, accuracy class, resolution, calibration/verification certificates, measurement uncertainty.
- **Required information:** Meter identifier/model/manufacturer/serial, measurement quantity/range/accuracy class/tolerance statement, resolution/quantization, calibration date/validity/certificate, test/verification status, uncertainty budget, sampling/averaging method, installation/commissioning records, sub-metering relationships.
- **Relevant OD-3 tolerance/check IDs:** All four tolerances' measurement uncertainty/detectability requirements; kW/state/aggregate/RM residual quality and acceptance; boundary validation for `EB`/`PV`/`GR`/`BAT`/`SOC`/`OBJ`/`EA` checks.
- **Likely responsible role/department:** Electrical/Metering/Instrumentation role with Facilities and third-party calibration provider records; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request meter register/inventory, calibration certificates/test reports, manufacturer datasheets and commissioning records from site/metering owner; no external contact in this step.
- **Required authorization:** Project-owner authorization; facilities/engineering document release; calibration provider/confidentiality restrictions.
- **Confidentiality considerations:** Meter IDs/locations/site security info may be sensitive; redact identifiers; restricted evidence archive.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. No meter or instrument documentation exists in repository.
- **Dependencies:** Owner confirmation; meter inventory/locations (EV-10); relevant data streams (EV-01/EV-02/EV-03/EV-04); engineering/utility approval.
- **Acceptance criteria for evidence quality:** Valid/current certificate or documented calibration status; accuracy/resolution/uncertainty traceable to each data stream/meter; measurement boundary identified; missing certificates documented as limitations/blockers; copies archived with checksums; no invented meter specs.

### EV-07 — Electrical single-line diagram

- **Evidence ID:** EV-07
- **Description:** Verified actual-site electrical single-line diagram (SLD)/schematic showing PV, battery, grid, loads, buses, inverters, meters, switchgear/protection and boundaries.
- **Required information:** As-built/verified SLD with source/bus/load/inverter/battery/grid connections, AC/DC sections, switchboard/transformer/grid point, meter positions, protection/isolation, voltage levels, equipment ratings relevant to model scope; revision/date/approval/engineering signoff.
- **Relevant OD-3 tolerance/check IDs:** Engineering/physical validity for all keys; directly relevant to `PV-04` inverter limit, `BAT-01`/`BAT-02`/`BAT-04`/`BAT-06`, `GR-01`–`GR-04`, `EB-01` boundary, `SOC`/`EA-04`, and `OBJ` cost/tariff boundary; determines which checks/scenarios are applicable.
- **Likely responsible role/department:** Electrical Engineering/Facilities Engineering with qualified site electrical engineer; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request approved as-built SLD/drawings and engineering review/confirmation from responsible engineering role; do not infer from conceptual illustration/reference sketch.
- **Required authorization:** Project-owner/engineering document release; site security/confidentiality approval; engineering signoff authority.
- **Confidentiality considerations:** Site electrical layout/infrastructure may be security-sensitive; restricted access; redact identifiers/public file if needed; do not commit sensitive drawings.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. `diagrams/system-architecture.mmd`/`energy-flow.mmd` are logical/reference, explicitly not physical/construction drawings; conceptual illustration/reference sketch are not SLDs; D-08/INV-07 pending.
- **Dependencies:** Owner confirmation and engineering verification authorization; EV-08/EV-10; D-08/R-07 resolution or explicit limitation; site access/document custody.
- **Acceptance criteria for evidence quality:** Drawing identified as actual/verified with revision/date/approval; matches installed equipment/meter locations; AC/DC boundary, inverter topology, common AC bus confirmation and protection constraints explicit; signed/approved by qualified engineering role or clearly marked unverified with gap/risk recorded; cannot use sketch/illustration as substitute.

### EV-08 — PV and battery inverter specifications

- **Evidence ID:** EV-08
- **Description:** Manufacturer/commissioning specifications for PV inverter(s) and battery inverter/converter(s), including topology, ratings, limits and efficiency/conversion basis.
- **Required information:** Model/type/serial, DC/AC topology (string/central/hybrid/shared/separate), rated AC/DC capacity/power [kW/kWp], efficiency/conversion losses, voltage/current/MPPT limits, protection/grid-code/curtailment capabilities, firmware/configuration, commissioning/installation records; distinction manufacturer spec vs verified installation setting.
- **Relevant OD-3 tolerance/check IDs:** Engineering/equipment constraints for all tolerance scenarios; `validation_residual_tolerance_kw` (`PV-04` optional inverter limit, `PV-01`–`PV-03`, `BAT-01`/`BAT-02`/`BAT-04`, `GR-02`, `EB-01`), `validation_residual_tolerance_kwh`/derived `SOC-02` (battery efficiencies/conversion), `validation_residual_tolerance_kwh_aggregate` (`EA-02`–`EA-04`), `validation_residual_tolerance_rm` (`OBJ-02` degradation/throughput if applicable); R-07/D-08.
- **Likely responsible role/department:** Electrical/PV Engineering with Procurement/Asset Management for equipment records; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request manufacturer datasheets, commissioning/installation records, inverter configuration reports and asset register from engineering/procurement; no contact with vendors in this step.
- **Required authorization:** Project-owner authorization; engineering/procurement document release; vendor confidentiality/NJA considerations.
- **Confidentiality considerations:** Vendor/contract/site identifiers may be confidential; redact/restricted archive.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. Example `max_ac_output_kw: null`; no inverter specs; R-07/D-08 unresolved.
- **Dependencies:** Owner confirmation/engineering records; EV-07 SLD; EV-09 battery specs; actual installed topology confirmation; D-08/R-07 engineering decisions.
- **Acceptance criteria for evidence quality:** Matches installed model/serial/topology; ratings/limits/efficiency basis documented and units clear; verified configuration vs datasheet distinguished; as-built commissioning evidence/revision recorded; supports or explicitly rejects common AC bus/inverter constraint assumptions; archived with checksums.

### EV-09 — Battery technical specifications

- **Evidence ID:** EV-09
- **Description:** Actual battery/BESS manufacturer and commissioning specifications and operational limits (if battery installed).
- **Required information:** Battery chemistry/type/model/serial/installation date, nominal energy capacity [kWh], usable SOC/energy window, min/max SOC/voltage/temperature limits, charge/discharge power limits, round-trip/charge/discharge efficiencies, C-rate/derating, BMS/controls, degradation/warranty/throughput/ageing data, AC/DC coupling/converter interface, safety/maintenance constraints.
- **Relevant OD-3 tolerance/check IDs:** `validation_residual_tolerance_kwh` (`SOC-03`/`BAT-05`), derived `SOC-02` (`validation_residual_tolerance_kw` × Δt), `validation_residual_tolerance_kwh_aggregate` (`EA-04`), `validation_residual_tolerance_kw` (`BAT-01`/`BAT-02`/`BAT-04`/`BAT-06`), `validation_residual_tolerance_rm` (`OBJ-02` degradation if non-zero), `EA-05` processed SOC.
- **Likely responsible role/department:** Electrical/Battery Engineering with Procurement/Asset Management/O&M; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request manufacturer datasheets, commissioning/acceptance test reports, warranty/degradation records and BMS configuration from engineering/procurement/O&M; verify installed configuration vs specification.
- **Required authorization:** Project-owner authorization; engineering/procurement/O&M document release; vendor confidentiality.
- **Confidentiality considerations:** Vendor contract/warranty/site equipment details may be sensitive; restricted archive/redaction.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. **Conditional on installed battery**; example config values 150 kWh/15–135/75/50 kW/0.95/0.0 are illustrative, not specs; D-09 non-zero degradation calibration deferred.
- **Dependencies:** Owner confirmation of battery existence/scope; EV-03 battery telemetry/BMS; EV-07/EV-08; engineering validation; D-09 decision if degradation cost calibration sought.
- **Acceptance criteria for evidence quality:** Matches installed equipment/configuration; capacity/usable window/efficiency/power limits/units documented; measured vs datasheet vs configured distinction; commissioning/warranty/degradation evidence traceable; no illustrative value treated as spec; archived. If no battery installed, owner/engineering confirmation of absence and battery checks/scenarios `NOT_APPLICABLE` per approved config.

### EV-10 — Meter boundary and installation information

- **Evidence ID:** EV-10
- **Description:** Physical/logical meter locations, measurement boundaries, upstream/downstream relationships and mapping to model variables/bus.
- **Required information:** Meter location(s), panel/switchboard/feeder, AC/DC side, upstream/downstream of PV/battery/grid/load, whether meters are utility-owned/site-owned, voltage/current transformer ratios, wiring/CT/PT details, sub-metering coverage/gaps, calibration/sealing, single-line cross-reference, installation date/revision.
- **Relevant OD-3 tolerance/check IDs:** All four tolerances' measurement/boundary validity: `EB-01`/`PV`/`GR`/`SC`/`BAT`/`SOC`/`EA`/`OBJ` boundary applicability and measurement uncertainty, `EA-05` processed reconciliation, `RM` tariff/billing boundary.
- **Likely responsible role/department:** Electrical/Metering/Facilities with Utility Liaison for utility meter boundary; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request meter schedule/as-built wiring/installation records/photos/diagrams and utility meter details from facilities/engineering/utility owner; no site visit or external contact in this step.
- **Required authorization:** Project-owner authorization; electrical/utility/site security approval; meter data sharing authorization.
- **Confidentiality considerations:** Electrical infrastructure/meter locations are security/commercially sensitive; restricted archive; redact public identifiers.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. Architecture states physical meter locations outside verified scope; no meter info in repo.
- **Dependencies:** Owner confirmation; EV-06/EV-07; utility coordination; EV-01/02/03/04 data sources; engineering verification.
- **Acceptance criteria for evidence quality:** Each data stream mapped to a verified meter/boundary; meter IDs/locations/CT ratios documented; coverage/gaps explicit; cross-referenced to SLD and calibration records; approved by electrical/engineering role; uncertainty boundaries clear; no assumed common AC bus/meter mapping without confirmation.

### EV-11 — Time synchronization and data acquisition system information

- **Evidence ID:** EV-11
- **Description:** Source data acquisition systems/loggers/BMS/EMS/meter clocks, sampling/aggregation settings and time synchronization documentation.
- **Required information:** DAS/logger/EMS/BMS/utility meter platform identifiers/versions, sampling frequency, averaging/aggregation method, interval timestamps (start/end), timezone/DST settings, NTP/GPS/clock synchronization status/drift/audit, data export/retention method, sensor update rates, missing-data/fault flags, data pipeline/ETL transformations.
- **Relevant OD-3 tolerance/check IDs:** All four tolerances' timebase/interval validity: `validation_residual_tolerance_kw` per-interval residuals, derived `SOC-02` (`τ_kW × Δt`), `validation_residual_tolerance_kwh` state sampling, `validation_residual_tolerance_kwh_aggregate` horizon sums/`OBJ-05`, `validation_residual_tolerance_rm` interval cost sums/objective metadata; `EA-05`.
- **Likely responsible role/department:** IT/OT/Controls/Data Acquisition or Metering/Energy Management role; role only.
- **Evidence custodian:** TO BE CONFIRMED by project owner.
- **Acquisition method:** Request DAS/EMS/BMS/meter configuration sheets, time-sync logs, data dictionary/export specifications, sample export and transformation documentation; no system access until authorized.
- **Required authorization:** Project-owner authorization; IT/OT security/access approval; vendor/system confidentiality.
- **Confidentiality considerations:** System architecture/hostnames/IPs/account identifiers are sensitive; restrict/redact; secure archive.
- **Current status:** `NOT_AVAILABLE` in repository; `REQUIRES_OWNER_CONFIRMATION`. V1 schema/interval conventions and synthetic dataset conventions exist, but no real DAS/time-sync documentation.
- **Dependencies:** Owner confirmation/IT authorization; EV-01/EV-02/EV-03/EV-04 data sources; EV-10 meter boundaries; clock/synchronization verification.
- **Acceptance criteria for evidence quality:** Documented sampling/averaging/interval/timezone/DST/clock sync and transformation rules; align data to V1 hourly model or approved mapping; timestamp/interval uncertainty quantified/assessed; reproducible extraction/archive; no silent resampling/timezone shift.

---

## 2. Data Availability Questionnaire

Questions for the project owner to use with relevant departments/roles. Do not assume any department, meter, platform, battery, PV system or document exists; answer "not applicable/unknown/does not exist" where appropriate.

1. **Existence and location:** Does the requested evidence exist for this building? If yes, where is it stored (system, platform, archive, document repository, external provider), and who maintains it? If no, state so; do not substitute synthetic data.
2. **Ownership and custody:** Who owns and maintains each dataset/document (role/department), and who can authorize access and act as evidence custodian?
3. **Historical period:** What historical period is available (start/end dates/timezone), including whether it covers representative seasons/load/solar/tariff/battery operating conditions and the permitted collection period?
4. **Sampling interval and timestamp convention:** What is the native sampling/averaging interval, timestamp convention (interval start/end), timezone/DST handling, clock source/synchronization, aggregation method and missing/duplicate/fault flags? Can the data be mapped to V1 hourly 24-interval-day requirements?
5. **Measured, estimated or calculated:** Is each data stream measured, estimated/forecast, calculated/model-derived or a mixture? What is the measurement point/method, and can it be verified as independent of the optimization model?
6. **Equipment/meter identification and specifications:** What meters, inverters, battery/BMS, PV array, logger/DAS and meters are installed (if any)? Are meter models, accuracy classes, resolutions, calibration certificates, CT/PT ratios and measurement boundaries available?
7. **Engineering/topology records:** Is an as-built single-line diagram, inverter/battery topology, AC/DC coupling, meter location map, equipment ratings/limits, protection/operational constraints or common AC bus confirmation available? (The conceptual illustration/reference sketch alone does not answer this.)
8. **Tariff and billing:** What actual tariff schedule/effective periods/TOU periods/rate precision/rounding rules and billing/utility statements exist? Are demand, fixed, tax or export-credit charges present? (V1 modeling scope currently covers only grid import energy cost + configured degradation cost; identify scope/decision needed if billing differs.)
9. **Battery/PV applicability:** Is a PV system and/or battery actually installed and included in scope? If battery is absent, confirm no battery telemetry is required and `battery.enabled: false` is the intended configuration; if present, provide battery capacity/usable SOC/efficiency/power limits, SOC measurement method/accuracy and degradation/throughput records if available.
10. **Export format:** Can data be exported in CSV or another documented format with data dictionary/schema, full-precision values, timestamps/timezone, units and provenance (so it can be validated/mapped to V1 or approved mapping)? What extraction/export tool/process is used?
11. **Data sharing and confidentiality:** Is sharing with the project team/evidence archive authorized? Under what confidentiality/redaction/anonymization/retention/access controls? What data may not be placed in the repository?
12. **Supporting data:** Are weather/irradiance, sub-metering, occupancy, maintenance/degradation, utility bills, commissioning reports or other supporting records available (optional/supporting)?

---

## 3. Data Collection Strategy (Staged, Planning Only)

No stage is executed in Step 13. Future stages require explicit owner authorization and must follow D-27.

| Stage | Purpose | Entry criteria | Exit criteria | Evidence deliverables |
|---|---|---|---|---|
| **Stage A — Availability confirmation** | Establish what evidence exists, where, owned by whom, and what is absent/unverified; confirm installed equipment existence (PV/battery/meter). | Step 13 plan reviewed by owner; no data collection yet; questionnaire issued through owner-approved channel only (no department contact in this planning step). | Completed questionnaire/response register; inventory of available/partially available/not available evidence; owner confirms equipment existence and identifies custodian candidates; open gaps/risks recorded; no fabricated/assumed answers. | Completed availability questionnaire, evidence inventory/dependency register, gap list, proposed custodian/authorization roles, initial scope/risk note. |
| **Stage B — Authorization and access approval** | Obtain explicit data-sharing, confidentiality, retention, permitted-period and access approvals; designate evidence custodian. | Stage A responses identify candidate evidence/custodians; owner accepts need for formal authorization. | Recorded owner authorization for data sharing and permitted collection period; confidentiality/anonymization/retention/access rules; named role custodians; approved evidence archive location; approved extraction/contact process; any owner decision to defer scope recorded. | Signed/recorded authorization decision, data-use/confidentiality/retention plan, custodian/access matrix, permitted collection-period/scope statement. |
| **Stage C — Engineering and meter documentation** | Obtain/verify meter specs/calibration, boundary/installation, SLD, inverter/battery specs and topology; resolve or explicitly record engineering assumptions/limitations. | Stage B authorization for engineering/meter documents; identified responsible engineering/metering roles; equipment existence known. | Verified document set received and traceable; meter boundaries/accuracy/resolution documented or gaps recorded; SLD/topology/equipment specs received or unresolved limitations explicitly accepted by owner; D-08/R-07/D-09/D-MR-07 status addressed or retained with consequence; no sketch-based inference. | Controlled document archive, verification checklist, assumption/limitation log, meter/calibration register, engineering confirmation or owner deferral decision. |
| **Stage D — Operational data extraction** | Extract approved operational datasets in documented format with provenance/checksums and without unauthorized transformation. | Stage B authorization/permitted period/access approved; Stage C boundary/equipment metadata sufficient to interpret streams and interval/timezone mapping; extraction method/data format approved. | Raw/immutable exports received with data dictionary, extraction log, checksums, source/meter IDs and extraction date; no unexplained gaps/duplicates/alterations; extraction reproducible; confidentiality controls applied. | Raw evidence dataset archive (outside public repo as needed), checksums/manifest, extraction scripts/logs or vendor export reports, metadata catalog and data dictionary. |
| **Stage E — Data quality and provenance assessment** | Validate data against V1 schema/approved mapping; assess timebase, completeness, duplicates/missing/outliers, meter/measurement uncertainty, provenance/governance and representativeness. | Stage D raw evidence received; approved quality criteria/protocol; data custodian available for clarifications. | Quality assessment completed; issues/gaps/limitations documented; validated scenario dataset(s) and transformations traceable/reversible/approved; reproducibility test successful (raw→processed reproducible); data quality acceptance or explicit owner limitation/deferral decision; no silent fill/cleanup. | Data quality/provenance report, validation results, issue/correction log, validated dataset(s) and mapping to V1 schema, checksum/reproducibility record, gap/limitations register. |
| **Stage F — Calibration readiness review** | Independently confirm whether evidence package meets D-27 protocol/evidence requirements and whether to authorize future calibration; do not execute calibration here. | Stage E quality/provenance assessment complete; authorized non-production residual-capture harness/diagnostic plan specified/approved separately; owner request for readiness review. | Independent review report records whether evidence is sufficient for each OD-3 key/check scope, lists remaining gaps/owner decisions; owner explicitly decides whether/when to authorize future calibration or defer; all four numeric keys remain `null` until separate numeric-value approval; no production `PASSED` claim. | Independent readiness-review report, evidence-package index, traceability matrix, open-issue/owner-decision register, recommendation to authorize/defer future calibration. |

---

## 4. Minimum Evidence Package for Assessing Calibration Feasibility

### 4.1 Mandatory for a specific tolerance/check (conditioned on installed/approved scope)
| Tolerance key / calibration activity | Minimum mandatory evidence |
|---|---|
| `validation_residual_tolerance_kw` | Validated real time-series scenarios (load/PV/tariff/config as applicable) with timestamp/timezone/interval metadata; accepted full-precision solver dispatch/residual data and solver metadata; real-data quality/provenance; meter/boundary/measurement metadata; applicable equipment limits/topology (including conditional battery/PV if present); residual-capture harness capability (future prerequisite). |
| `validation_residual_tolerance_kwh` | If battery is installed/enabled: validated real battery configuration/specifications (capacity/usable SOC bounds/efficiency/power limits), verified SOC method/accuracy and measured battery/SOC operating evidence or approved validation evidence, full-precision solved SOC/charge/discharge data, time-series scenarios, meter/battery metadata. If no battery is installed/approved disabled: explicit engineering/owner confirmation of absence; SOC/battery-dependent checks are `NOT_APPLICABLE` under disabled-battery config; do not require battery measurements or fabricate them. |
| `validation_residual_tolerance_kwh_aggregate` | Validated complete-horizon (V1 24 hourly intervals or approved mapping) real scenarios across representative operating conditions; full-precision dispatch/energy sums and SOC endpoints; processed full-precision summary data; solver metadata; Stage 2 curtailment objective metadata/epsilon scenario if two-stage is in calibration scope; timebase/interval/provenance evidence. |
| `validation_residual_tolerance_rm` | Verified real tariff schedule/effective periods/rate precision/TOU/billing components; actual billing/utility records/reconciliation data where available; measured/approved grid import data supporting boundary/cost validation; real scenario inputs/dispatch/objective metadata; battery degradation specs/throughput/economic evidence if non-zero degradation cost calibration is sought; meter/billing boundary and precision/rounding evidence. |
| All tolerances — measurement/engineering validity | Verified meter/measurement documentation/accuracy/resolution/boundary; engineering/topology evidence (SLD, inverter/battery specs, meter locations, common AC bus confirmation or explicit approved limitation) sufficient for the applicable model scope; data governance/provenance/confidentiality/retention records; real-building data independent of the optimization model (where used as measured evidence). |

### 4.2 Conditional on installed equipment or measurement boundary
- **Battery installed/enabled:** EV-03 telemetry/SOC, EV-09 battery specs, battery BMS/meter boundary, EV-08 battery inverter specs, efficiency/degradation records, battery terminal policy/config validation; required for state/battery/aggregate/RM battery-related checks. **If no battery installed/confirmed:** do not require battery measurements; record engineering/owner confirmation of no battery and use approved disabled-battery configuration; do not infer battery existence from conceptual sketch/reference image.
- **PV installed:** EV-02 PV/inverter output, EV-08 PV inverter specs, PV meter/boundary; if no PV installed, record confirmed no-PV condition and use documented zero/no-PV scenario inputs (not synthetic fabricated values), noting applicable PV checks may be N/A/zero-output behavior under approved scope.
- **Grid import measurement boundary:** EV-04/EV-10; optional supporting evidence for scenario execution, but mandatory supporting evidence if validating metered boundary/tariff/cost behavior or making measured-operation claims (protocol §4).
- **Metering/measurement boundary coverage:** EV-06/EV-10; required where measurement uncertainty/boundary is relied on; if absent, affected calibration feasibility must be explicitly limited/deferred.
- **Battery degradation cost non-zero:** EV-03/EV-09 degradation/throughput/warranty/economic evidence plus engineering validation (D-09); conditional on seeking non-zero degradation-cost model/economic calibration.

### 4.3 Supporting evidence (strengthens confidence; not always mandatory if owner-approved limitations)
- Measured grid import interval data for boundary/tariff reconciliation; battery charge/discharge/SOC measurements for battery-model validation (when installed); weather/irradiance/temperature data for PV realism/uncertainty; sub-metered load/HVAC/lighting breakdown; utility bills and interval-to-bill reconciliation; commissioning/acceptance tests; maintenance/degradation records; DAS/time-sync logs; equipment nameplate/asset register; data-quality audits.

### 4.4 Optional contextual data (not a substitute for required evidence; do not use to invent assumptions)
- Occupancy/calendar/operating schedule, seasonal context, building metadata/layout (conceptual only, not engineering evidence), event/maintenance logs, non-V1 load categories, weather forecasts (distinguish historical measurements from forecasts), non-binding benchmark context. These may aid interpretation/representativeness but cannot replace mandatory measured/engineering evidence or be treated as physical/topology proof.

---

## 5. Risk and Contingency Matrix

| Risk | Impact / which calibration activities are prevented or limited | Contingency / owner action (no synthetic replacement) |
|---|---|---|
| No access to historical operational data | Prevents real-data calibration of all four OD-3 keys: no real output/objective/residual distributions; cannot establish production calibration evidence; software tests/synthetic data cannot substitute. | Owner confirms alternative internal archive/access authorization or approved collection period; if none, defer calibration and retain `null` keys/`NOT_RUN` status; record decision. |
| Incomplete meter coverage | Prevents/limits validated boundary/measurement uncertainty for affected load/PV/battery/grid streams; blocks/limits kW/RM/aggregate calibration and physical boundary validation if coverage gaps affect required variables. | Obtain meter/boundary audit and additional approved metering/engineering evidence; restrict/defer affected calibration scope; document gap as limitation; do not infer missing values or use synthetic data. |
| Incompatible sampling intervals | Prevents valid mapping to V1 hourly/24-interval model or approved horizon; blocks all tolerance calibration requiring residual/scenario consistency; resampling may alter uncertainty. | Obtain native data/document aggregation; require approved, documented mapping/resampling method and uncertainty analysis; if not approvable, defer calibration or adapt scope under separate approval (no silent resampling). |
| Missing meter certificates/specs | Prevents/limits measurement-uncertainty/accuracy/resolution assessment and evidence quality acceptance; may block production calibration approval and detectability justification for all keys. | Request calibration certificates/manufacturer records; if unavailable, document limitation and owner risk decision; may defer or restrict calibration until documented. |
| Unverified topology / common AC bus | Prevents physical/engineering validity confirmation; blocks reliance on PV-04/inverter limits, battery/grid boundary/check applicability and D-08/R-07 assumptions; model/physical mismatch cannot be hidden in tolerance. | Engineering verification/as-built SLD/inverter/battery specs; owner decision to verify or explicitly retain assumption/limit scope; do not infer topology from sketch; may block engineering-validity/production approval. |
| Missing battery telemetry/specs (when battery installed) | Prevents/limits `validation_residual_tolerance_kwh` calibration, battery-related `kw`/aggregate/RM checks, SOC/efficiency/terminal-policy validation and degradation-cost evidence. If no battery is installed, not a blocker for disabled-battery scope—but absence must be confirmed, not assumed. | Confirm battery existence/scope; obtain BMS/telemetry/specs or owner approves disabled/no-battery scope and defers battery-specific calibration; do not fabricate battery measurements. |
| Incomplete tariff records/billing precision | Prevents/limits `validation_residual_tolerance_rm` calibration, real cost/tariff precision/reconciliation, degradation-cost calibration if applicable; blocks production RM value approval. | Obtain tariff contract/schedule/billing/interval reconciliation; clarify demand/fixed/tax components/scope decision; if incomplete, defer RM calibration/retain `null`; no placeholder tariff as real. |
| Confidentiality restrictions | May delay/prevent evidence acquisition or require anonymization/secure handling; if data cannot be shared under approved controls, respective calibration activities cannot proceed. | Owner/legal/confidentiality approval, secure evidence archive, redaction/anonymization, role-based access; record permitted-use scope; defer where no authorized sharing path exists. |
| Insufficient representative operating periods | Prevents/limits robust production residual distributions/scale/seasonal/battery/tariff coverage; risks unrepresentative candidate tolerance values; may block owner approval. | Owner approves extended collection period or representative subset with documented limitations; defer calibration until sufficient real period/conditions are available; do not extrapolate synthetic data. |
| No authorized non-production residual-capture harness | Prevents obtaining numeric residuals for tolerance-dependent checks while production OD-3 keys stay `null`; blocks evidence collection execution (not ordinary software tests, which remain null-key/test-fixture based). | Specify/approve calibration-only diagnostic harness separately under D-27/governance; no production `PASSED` from diagnostic values; may delay Stage F/calibration. |
| No PV/installed equipment or no PV data | Limits PV-related checks/scenarios; if no PV installed, documented scope may make PV-specific checks non-applicable/zero-PV; if PV installed without data, blocks PV-related calibration. | Confirm installed equipment scope/approved configuration; record absence if applicable; obtain PV data/specs if installed; do not fabricate PV values from sketch. |
| Meter/DAS time-sync or data-quality failure | Prevents interval alignment/horizon/aggregate/state residual validity and uncertainty assessment; can block all keys. | Obtain DAS/time-sync documentation, clock alignment correction/re-extraction and quality audit; defer if unresolved; no silent timezone/resampling changes. |

**No missing physical evidence may be replaced with synthetic datasets, invented values, or assumed equipment.** Synthetic data remain software-test/methodology evidence only under D-27.

---

## 6. Owner Decision Points

The following decisions require explicit owner approval; none are made in this plan:

1. **Data sharing and authorization:** Whether real operational/meter/billing/engineering documents may be shared with the project team/evidence archive, under what access/confidentiality controls and for what purpose.
2. **Permitted collection period:** Which historical/operating period(s) may be collected/used, considering representativeness, availability, confidentiality and retention.
3. **Data anonymization/redaction:** Required level of anonymization/aggregation/redaction for meter IDs, account numbers, tariff/commercial data, site/security info and public documentation.
4. **Evidence custodian:** Designation of data/evidence custodian role(s), archive location and responsibility for integrity/retention/reproducibility.
5. **Engineering verification:** Whether to commission/obtain qualified engineering verification of single-line diagram, inverter/battery topology, meter boundaries, AC/DC coupling, equipment specs and common AC bus (D-08/R-07), and how to resolve or retain D-09/D-MR-07 limitations.
6. **Proceed or defer calibration:** Whether evidence is sufficient to proceed with future OD-3 calibration or to defer calibration due to missing data/meter/engineering/tariff evidence; confirmation that all four numeric keys remain `null` and fail-closed status remains.
7. **Additional scope decisions (as applicable):** Confirm whether battery is installed/in scope (`battery.enabled`), PV installation/scope, whether Stage 2 two-stage calibration/epsilon scenarios are in scope, whether non-zero degradation-cost calibration is sought, and whether real bill components outside V1 (demand/fixed/tax) require separate scope decision rather than assumption.
8. **Calibration harness/evidence plan authorization:** Whether to authorize a future non-production residual-capture harness/diagnostic configuration and pre-registered calibration evidence/statistics plan under D-27 before evidence collection/calibration (not constructed in this step).

No owner decision is implied by this plan; record decisions through `docs/decision-log.md` when made.

---

## 7. Dependencies and Recommended Next Action

### Dependencies
- Step 13 plan owner review and acceptance (planning only).
- D-27 protocol remains approved for methodology/evidence requirements only; no change to D-27 or prior decisions.
- Stage A availability responses from owner/departments (owner-mediated; no department contact in this step).
- Stage B authorization/confidentiality/custodian/evidence archive approval.
- Stage C engineering/meter/tariff documentation (including D-08/R-07/D-09/D-MR-07 confirmation or explicit limitations).
- Stage D/E real data extraction/validated quality/provenance package.
- Approved non-production residual-capture harness/diagnostic mechanism and pre-collection evidence/statistics plan.
- Future independent review/owner numeric-value decision/production configuration; Phase 11 acceptance gate remains unsatisfied until then.

### Recommended next action
1. Project owner reviews this acquisition plan and the Step 12 readiness assessment.
2. Owner initiates **Stage A — Availability confirmation** using the questionnaire with relevant roles/departments through owner-approved channels (not performed in this step) and confirms whether real operational data, meters, engineering documents, equipment specs and tariff/billing records exist outside the repository.
3. Owner records data-sharing/authorization/custodian/scope decisions (Stage B) before any collection; if evidence is missing/unavailable, owner decides whether to defer calibration or authorize engineering/metering follow-up.
4. Do not execute calibration, build the harness, assign numeric tolerances, accept Phase 11 or start Phase 12 in Step 13.

---

## 8. Explicit Limitations

- This is a **documentation-only planning** document; no departments/external parties were contacted, no external systems/accounts accessed, no data retrieved/fabricated, no calibration/harness construction/tests/solver experiments performed.
- Repository evidence is absent for real operational data, meter documentation, engineering/topology and real tariff/billing records; organizational availability remains unknown and must be confirmed by the project owner through Stage A. Absence from this repository does not prove absence within the organization.
- Role/department labels are generic placeholders, not statements that such departments, meters, platforms, equipment or documents exist. No person names, meter IDs, vendors or systems are invented.
- The conceptual office illustration/reference sketch and logical architecture diagrams are not engineering drawings and do not establish actual topology, inverter configuration, meter boundaries, common AC bus or equipment specifications.
- Synthetic datasets remain software-test/methodology evidence only and cannot replace missing physical evidence; no synthetic replacement is proposed.
- No numeric OD-3 tolerance values are assigned/approved/recommended; all four keys remain `null`; no calibration or production `PASSED` claim is made.
- D-27 remains unchanged; Phase 11 acceptance gate remains unsatisfied; Phase 11 is not accepted; Phase 12 is not started.
- All future acquisition/engineering/calibration activities require separate owner authorization and must preserve confidentiality/security and reproducibility requirements of the approved protocol.

---

## Preserved Statuses

- OD-3 protocol: OWNER_APPROVED (D-27)
- OD-3 calibration: NOT_CALIBRATED
- Numeric tolerance values: NOT_APPROVED
- Phase 11: NOT_ACCEPTED
- Phase 12: NOT_STARTED

Only `docs/phase-11-step-13-evidence-acquisition-plan.md` was created; no source code, tests, configuration, datasets, optimization outputs, owner decisions or existing documents were modified; no commit or push was performed.
