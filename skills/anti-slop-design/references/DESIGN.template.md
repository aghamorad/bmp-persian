# DESIGN.md — Visual Identity & System Contract

> Every agent touching UI in this repository must read this file completely before editing. Take all colors, typography, spacing, radii, and motion tokens from here—never eyeball or invent near-duplicates.

## 1. Art Direction & Concept
- **Scene:** <One sentence: who, where, light, mood>
- **Concept:** <One-sentence visual metaphor from the product's world>
- **Target qualities (3):** <e.g., Tactile, calm, legible>
- **Anti-qualities (3):** <e.g., No neon SaaS glow, no nested cards, no generic template grid>
- **References studied (3+):**
  1. `<Reference 1>` — borrowed: `<rhythm / density / material / light>`
  2. `<Reference 2>` — borrowed: `<...>`
  3. `<Reference 3>` — borrowed: `<...>`
- **Chosen direction vs. road not taken:** <Why this direction won over the obvious #1 habit>

## 2. Color Roles (Tinted Neutrals, Never Raw Defaults)
- **Ground (primary surface):** `<token / hex>`
- **Elevated surface:** `<token / hex>`
- **Ink primary / secondary / muted:** `<tokens / hexes>`
- **Accent / signal (used sparingly):** `<token / hex>`
- **Semantic (success / warning / danger):** `<tokens / hexes>`

## 3. Typography & Hierarchy
- **Display font:** `<Font family + fallback>`
- **Body font:** `<Font family + fallback>` (Persian: `<e.g. Vazirmatn>`)
- **Mono / data font:** `<Font family, tabular-nums enabled>`
- **Scale & measure:** `<Display max, H1, H2, Body >= 14–16px, Caption >= 12px, measure 65–75ch>`

## 4. Layout Geometry & Surfaces
- **Spacing scale:** `<e.g. 4, 8, 12, 16, 24, 32, 48, 64px>`
- **Radii:** `<Controls vs. containers vs. pills>`
- **Elevation rule:** `<Shadow OR 1px border — never both ("ghost card")>`
- **Touch targets:** `<Minimum 44×44pt>`

## 5. Motion & Browser Surfaces
- **Motion character:** `<Tempo, easing, 0.0% idle CPU, prefers-reduced-motion>`
- **Browser surfaces:** `<::selection, caret-color, :focus-visible, scrollbar tokens>`

## 6. Explicitly Forbidden (Anti-Slop Bans)
- Purple/indigo-to-blue gradients
- Eyebrow/kicker labels above headings
- Nested cards or uniform icon+heading+text card grids
- Gradient text or decorative glass blur
- Emoji used as UI icons
- One-sided accent bars (`border-left: 4px solid` inside rounded boxes)

## 7. Learned Taste Rules (`learn-taste`)
<!-- Record user design corrections here with the rule, the WHY, and date -->
