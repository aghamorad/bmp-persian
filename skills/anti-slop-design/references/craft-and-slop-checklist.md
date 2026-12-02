# Craft Floor, Geometry & Edge-Case Reference

## 1. Visual & Structural Anti-Slop Checklist (Impeccable + Better Design)
| Category | Common AI Slop | Craft Standard |
|---|---|---|
| **Layout** | Everything inside rounded cards; nested cards; identical 3-column icon+title+text grids | Use whitespace, shared keylines, hairlines, and typographic contrast to group content. |
| **Headings** | Tiny uppercase tracked kicker/eyebrow above every `h2`; huge display title + tiny grey subtext | Delete the kicker; let the heading speak. Keep clear scale steps and `65–75ch` body measure. |
| **Color** | Purple/blue gradients; raw `#000`/`#fff`; gray text on colored surfaces | Tinted neutrals from the ground hue; ≥4.5:1 body contrast (≥3:1 large). |
| **Elevation** | Both 1px border AND wide soft shadow ("ghost card"); hard `4px 4px 0` offset shadow everywhere | Declare elevation once (border OR soft offset shadow). |
| **Icons** | Unicode emoji (`🚀`, `✨`, `⚡`) in buttons/nav; mixed icon stroke weights | Consistent single-weight icon library or crisp geometric SVG. |
| **Browser Chrome** | Default blue selection, unstyled scrollbars, missing `:focus-visible`, proportional numbers jittering | Theme `::selection`, `caret-color`, `:focus-visible`, scrollbars, and `tabular-nums`. |
| **Geometry** | Elements nudged by eye; inconsistent gaps between siblings | Equal intervals in flex/grid `gap`; shared vertical keylines for labels and controls. |

## 2. `break-ui` Failure Signatures & Exact Fixes (Emil Kowalski)
| What Breaks | Root Cause | Fix |
|---|---|---|
| Avatar/icon squished into oval | Flex child shrinking | `flex-shrink: 0` on fixed-size icons/avatars |
| Text overflows flex/grid box | `min-width: auto` default | `min-width: 0` on text column (`minmax(0, 1fr)` in grid) |
| Long email/URL breaks layout | No break opportunities | `overflow-wrap: anywhere` |
| Trailing `•••` / button clipped | Middle column ate width | `min-width: 0` on middle, `flex-shrink: 0` on action |
| Badge wraps onto two lines | Badge allowed to shrink | `white-space: nowrap; flex-shrink: 0` |
| `"1 members"` / `"0 member"` | Hardcoded plural | `Intl.PluralRules` or explicit singular/plural |
| Numbers jitter on update | Proportional figures | `font-variant-numeric: tabular-nums` |
| Persian/diacritic clipping | Tight `line-height` + `overflow: hidden` | Generous `line-height` (≥1.5 for Persian) |

## 3. `mobile-native` Platform Fixes (Emil Kowalski)
| Symptom on Real Phone | Exact Fix |
|---|---|
| Hover state stuck after tap | `@media (hover: hover) and (pointer: fine) { ... }` |
| Gray/blue flash on tap | `html { -webkit-tap-highlight-color: transparent; }` + explicit `:active` |
| `100vh` cut off by URL bar | `100dvh` (app shell) or `100svh` (hero) |
| iOS zooms page on input focus | Input `font-size >= 16px` (never `user-scalable=no`) |
| Laggy tap response | `touch-action: manipulation` + immediate `:active` feedback |
| Content under notch / home bar | `viewport-fit=cover` + `env(safe-area-inset-*)` |
| Pull-to-refresh hijacks scroll | `overscroll-behavior: none` on `html, body` |
