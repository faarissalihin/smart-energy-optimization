# Conceptual Building Illustration Notes

**Document:** `docs/illustration-notes.md`  
**Phase:** 04 — Conceptual Building Illustration  
**Status:** Approved by project owner on 2026-12-24 — policy note synchronised to approved Solar Surplus Charging on 2026-12-24 (owner visual re-check pending)  
**Date:** 2026-12-24  
**Related documents:** `PROJECT-ROADMAP.md` Phase 04, `AGENTS.md` §11, `docs/decision-log.md` D-14, `docs/architecture/system-architecture.md`

---

## 1. Purpose and Status

This document records the purpose, design content, assumptions, limitations and review requirements for the V1 conceptual office-building illustration.

The illustration is a **conceptual visual communication asset** for GitHub documentation and project presentation. It is **not** an engineering drawing, construction-ready document, physical topology verification or evidence that any equipment is installed in an actual building.

---

## 2. Deliverables

| File | Format | Purpose |
|---|---|---|
| `assets/images/office-building-concept.svg` | SVG | Editable vector source illustration |
| `assets/images/office-building-concept.png` | PNG, 1600×1050 | Rasterized illustration for documentation/presentation |
| `docs/illustration-notes.md` | Markdown | Purpose, content, assumptions, limitations and review notes |

The SVG file is the editable original design source. The PNG is exported from the SVG using Inkscape.

To regenerate the PNG after editing the SVG:

```bash
inkscape assets/images/office-building-concept.svg \
  --export-type=png \
  --export-filename=assets/images/office-building-concept.png \
  --export-width=1600
```

---

## 3. Visual Content

The illustration shows:

1. A generic modern office building labelled as conceptual, not a verified building layout or identified actual facility.
2. Rooftop solar PV panels labelled as conceptual.
3. A conceptual battery energy storage area with three battery storage cabinets and a SOC (kWh) label.
4. A conceptual electrical distribution panel/bus.
5. A utility grid connection with the label "Import only • No export".
6. A conceptual Energy Management System (EMS) box labelled as offline optimization and scheduling with no real-time equipment control.
7. Conceptual directional arrows for:
   - PV generation toward the conceptual distribution/load interface;
   - building electrical load;
   - grid import only;
   - battery charge (PV allocation accounting);
   - battery discharge to load.
8. A conceptual dashed EMS monitoring/optimization link labelled as not wiring.
9. A prominent disclaimer footer:
   - "Conceptual illustration — not an actual installed energy system."
   - "Not an engineering drawing. Equipment arrangement, sizes, ratings, meter locations and flow paths are illustrative only; no actual building layout or equipment specification is verified."
   - "V1 scope: Solar PV, Battery Energy Storage, Grid Import and Building Load. CHP and thermal systems are V2/future topics and are not shown."

---

## 4. Modeling Consistency and Limitations

This illustration is aligned at a conceptual level with `docs/architecture/system-architecture.md` and `docs/04-optimization-model.md`:

- **V1 energy components:** solar PV, battery energy storage, grid import and building electrical load only.
- **Grid export:** disabled in V1; the grid connection is labelled "Import only • No export".
- **Conceptual energy flows:** arrows indicate the logical relationships among components; they do not represent verified wiring, electrical single-line design, inverter topology or measured physical flows.
- **Inverter topology:** no inverter type, shared inverter arrangement or DC/AC topology is selected or depicted as confirmed. The electrical distribution block is conceptual only.
- **Solar Surplus Charging policy (approved 2026-12-24, MR-02):** the illustration note is updated to state that PV serves building load first, battery charging is permitted only from PV surplus, grid charging is not permitted in V1, and the common AC bus/topology remains conceptual and unverified.
- **Battery disabled state:** the illustration does not depict disabled-battery SOC as zero; the architecture and model rules remain: zero flows, `null` SOC/SOC%, no terminal SOC constraint, and no display as SOC 0 or 0% SOC.
- **CHP and thermal systems:** excluded from V1 and not shown; they remain V2/future topics.

No equipment capacities, efficiencies, ratings, tariffs, savings, payback periods, meter identities, building dimensions or actual equipment locations are shown or implied.

---

## 5. Relationship to Existing Reference Sketch

The existing `assets/reference/office-solar-sketch.jpg` was retained as reference material only in accordance with D-14 / INV-13:

- It is not used as an engineering drawing or as evidence of installed equipment.
- It includes CHP, which is a V2/future topic and is not part of V1 scope.
- The new Phase 04 illustration is a separate generic conceptual illustration and does not reproduce the reference sketch's specific building layout, labels or CHP system.

No actual layout or appearance of Wisma TNB is asserted by the new illustration.

---

## 6. Visual Asset Classification (AGENTS.md §11)

| Aspect | Classification |
|---|---|
| Creation method | Vector SVG created directly in code/markup and rasterized to PNG using Inkscape |
| External image-generation tool required | No |
| Requires diagram/design editor | Optional; SVG is directly editable in Inkscape or another SVG editor |
| Requires engineering review | Not as an engineering drawing; physical topology/equipment would require separate qualified engineering review |
| Project owner review | Required for building appearance, equipment arrangement and labels before acceptance |
| Construction-ready status | Not construction-ready; conceptual only |

---

## 7. Project Owner Review Checklist

- [x] Building appearance and labels are acceptable for a generic conceptual office building.
- [x] Rooftop PV, BESS area, electrical distribution, grid connection and EMS are understandable and clearly conceptual.
- [x] Energy-flow arrows are sufficiently clear and not misleading as verified physical wiring/topology.
- [x] Solar Surplus Charging policy note is accurate and visible (updated 2026-12-24 for approved MR-02 policy; visual re-review pending).
- [x] Conceptual disclaimer and "not an engineering drawing" statements are visible and clear.
- [x] No excluded V1 component (such as CHP) or unverified equipment specification is presented as installed fact.
- [x] SVG and PNG are consistent and suitable for GitHub documentation.
- [x] Project owner approves the illustration for documentation/presentation use (accepted 2026-12-24).

---

## 8. Known Limitations

- The illustration is not to scale and does not represent an actual building elevation, equipment room layout or electrical single-line diagram.
- Equipment appearance is generic and schematic; no vendor, model, rating or capacity is represented.
- Energy-flow arrows and EMS links are conceptual communication aids, not verified physical connections.
- The illustration must be labelled conceptual whenever reused in documentation or presentations.
- Any future change to the approved V1 architecture or scope must be checked against this illustration and this notes document.
