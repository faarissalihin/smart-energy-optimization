# V2 SVG Animation Prototype — Review Note

**Date:** 2026-12-27
**Branch:** `feature/svg-animation-v2-prototype`
**Status:** Two-path animation prototype for owner review — **not** the final animated diagram

> This prototype validates a restrained CSS-only animation treatment on two existing V2 energy-flow paths. It does not replace the legacy animated SVG, does not change the approved static V2 diagram, and does not authorize full animation integration.

## Purpose

Test whether a slow, subtle travelling pulse on selected V2 paths improves flow readability without changing the approved static composition, colour conventions, labels, legend, topology or conceptual boundaries.

Only two paths are animated:

1. Electrical power: Solar PV → Solar inverter.
2. Thermal supply: jacket-water heat recovery → conceptual building thermal interface.

All other connections and every label, legend entry, marker and disclaimer remain static.

## Files Created

| File | Purpose |
|---|---|
| `assets/images/smart-energy-building-animated-v2-prototype.svg` | Prototype SVG based on the approved static V2 SVG with two CSS-only pulse overlays |
| `assets/images/smart-energy-building-animated-v2-prototype-preview.png` | Static PNG preview (2240 × 1660); identical to the approved static V2 preview when animations are inactive |
| `assets/images/smart-energy-building-animated-v2-prototype-preview.gif` | Animated GIF preview (1600 × 1186, 67 frames, 12.0 s loop, 429,553 bytes) showing both pulses in context |
| `docs/v2-svg-animation-prototype-review.md` | This review note |

The static V2 SVG, legacy animated SVG, both source PNGs and all other existing files were left unchanged.

## Animated Paths and Directions

| Animation | Existing static group | Overlay path ID (new) | Direction | Base colour | Pulse colour |
|---|---|---|---|---|---|
| Solar PV → Solar inverter | `electrical-pv-to-inverter` (existing group ID) | `prototype-pulse-electrical-pv-inverter` | From rooftop PV terminal `(2050, 620)` along the existing electrical geometry to the inverter at `(1820, 1300)` | `#173f7a` dark blue | `#cfe0f5` light blue |
| Jacket-water heat supply → thermal interface | `thermal-jacket-supply` (existing group ID) | `prototype-pulse-thermal-jacket-supply` | From the plate heat exchanger at `(2918, 1510)` along the existing thermal supply geometry to the thermal interface manifold at `(2782, 1360)` | `#d9382e` red | `#ffd6d2` light red |

Both overlay paths use the exact same `d` geometry as their existing coloured base path. No legacy paths, labels or colours were copied from `smart-energy-building-animated.svg`.

## Animation Technique and Timing

- **Technique:** CSS-only `stroke-dashoffset` travel on a short dash overlay, with no JavaScript, no SMIL and no external dependencies.
- **Cycle:** `12 s linear infinite`; `pathLength="100"` normalises pulse travel across path lengths.
- **Shared keyframes:** `prototype-pulse-travel`:
  - `0%`: offset `0`, opacity `0`.
  - `3%` (~0.36 s): opacity `0.9`.
  - `25%` (~3.0 s): offset `-100`, opacity `0.9`.
  - `27%` (~3.24 s): offset `-100`, opacity `0`.
  - `27% → 100%`: hidden until the next cycle.
- **Electrical pulse:** animation delay `0 s`; dash pattern `14 86`; stroke width `4.2` inside the existing 9 px base stroke; maximum opacity `0.9`.
- **Thermal supply pulse:** animation delay `5 s`; dash pattern `22 78`; stroke width `4.2` inside the existing 9 px base stroke; maximum opacity `0.9`.
- **Staggering:** electrical active window is approximately `0–3.24 s`; thermal supply active window is approximately `5.0–8.24 s`. The two pulses are not simultaneous, and most of the 12 s cycle is static.
- **Visual hierarchy:** base paths, casings, arrow markers and topology are unchanged. The pulse is narrower than the base stroke, has no glow/filter, and uses a same-hue light tint.
- **No other animation:** only the two overlay paths carry the `.prototype-pulse` class and animation. No other element has an animation declaration.

## Reduced-Motion Behaviour

The prototype includes:

```css
@media (prefers-reduced-motion: reduce) {
  .prototype-pulse { animation: none; opacity: 0; }
}
```

When reduced motion is enabled, both overlay paths disappear and the original solid static connections are shown without animation. The overlay paths also carry `opacity="0"` as a static fallback, so the diagram remains complete if CSS animation is unsupported or disabled.

## Preview References

- **Static PNG:** `assets/images/smart-energy-building-animated-v2-prototype-preview.png` (2240 × 1660)
- **Animated GIF:** `assets/images/smart-energy-building-animated-v2-prototype-preview.gif` (1600 × 1186, 67 frames, 12.0 s loop)

The GIF was produced from actual headless Chromium renders of the prototype SVG, stepping the real CSS animations (`document.getAnimations()`) through the 12 s cycle at 0.1 s intervals for the active windows and holding static frames between them. It is not a manually drawn or unrelated animation. GIF palette quantisation is limited to 256 colours; the SVG remains the exact visual reference.

## Validation Performed and Results

| Check | Result |
|---|---|
| Prototype SVG XML validation | Passed (`xml.etree.ElementTree` parsed successfully) |
| Inkscape 1.2.2 render | Passed; `2240 × 1660` PNG rendered |
| Static PNG comparison to approved static preview | Passed; `compare -metric AE` reported `0` differing pixels |
| Embedded image count | Exactly 1 `<image>` |
| Embedded PNG byte match | Passed; decoded bytes equal the static SVG embedded PNG and `assets/reference/smart-energy-building-isometric-v2.png` (SHA-256 `90c3ac...76d0cd6c`) |
| Static IDs/labels/text/accessibility preserved | Passed; no static IDs missing, all 38 text strings identical, root `width`, `height`, `viewBox`, `role="img"`, `aria-labelledby`, `<title>` and `<desc>` unchanged |
| Only two paths animated | Passed; only `prototype-pulse-electrical-pv-inverter` and `prototype-pulse-thermal-jacket-supply` have `.prototype-pulse`; no other element carries animation |
| Pulse geometry matches base path | Passed for both paths; markers remain on the original base paths only |
| JavaScript / SMIL / external dependencies | None introduced; only the existing embedded PNG data URI is present |
| CSS animation rule scope | One shared `@keyframes prototype-pulse-travel`; animation declarations limited to `.prototype-pulse` and the reduced-motion override |
| Reduced-motion CSS present | Passed; `.prototype-pulse { animation: none; opacity: 0; }` |
| Browser animation test | Passed in cached headless Chromium (revision 1255, Playwright-core 1.65.0): 2 running CSS animations (`prototype-pulse-travel`), computed opacity/dash offset sampled at `t = 300, 1500, 3000, 6500, 8000 ms`, phases matched the electrical-then-thermal sequence |
| Browser reduced-motion test | Passed with `reducedMotion: 'reduce'`: `document.getAnimations().length === 0`; both pulse paths computed `opacity: 0`, `animation-name: none` |
| GIF properties | 67 frames, 1600 × 1186, infinite loop (`Iterations: 0`), total delay 1200 cs = 12.0 s |
| Legacy/static/source preservation | Static V2 SVG SHA-256 `f38949ae...1937173`; legacy animated SVG `2f9d64d6...0b3cb9c`; V2 PNG `90c3ac...76d0cd6c` — all unchanged |

## Known Limitations

- **Prototype only:** only two approved paths are animated; the remaining connections are intentionally static. This is not the full animated diagram.
- **GitHub rendering not yet verified:** CSS animation support in GitHub README SVG/image contexts varies. The static base remains fully understandable if animation does not play; actual GitHub rendering must be checked after the branch is pushed.
- **Browser coverage:** animation was tested in headless Chromium and static rendering in Inkscape 1.2.2; Firefox, Safari, mobile browsers and actual GitHub page contexts were not tested.
- **GIF fidelity:** the GIF is a 256-colour, 1600 × 1186 preview generated from the actual CSS timeline; subtle banding and timing rounding are possible. Use the SVG for exact behaviour.
- **Inherited static diagram limitations:** legacy background pipe fragments and the `REVIEW DRAFT · STATIC` badge remain unchanged from the static V2 source because preserving the approved diagram was required.
- **No full integration:** the legacy animated SVG was not modified; README and documentation other than this review note were not updated.

## Statement

This is a **two-path animation prototype** for owner review only. It is not the final animated diagram, does not change V2 acceptance or model status, and does not authorize full SVG integration or merging into `main`.
