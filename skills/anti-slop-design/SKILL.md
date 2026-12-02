---
name: anti-slop-design
description: Universal anti-slop UI/UX design intelligence, art direction, and visual
  quality-control system for all agents and harnesses. Synthesizes Impeccable (PRODUCT.md,
  DESIGN.md, modes, craft floor, bans), Better Design (art direction before coding,
  rut/calibration refusal, measured layout geometry across web, native macOS/iOS/Android,
  desktop, and games), and Emil Kowalski's design engineering skills (break-ui edge-case
  stress testing, mobile-native CSS/touch rules, review-animations motion craft, learn-taste
  rule capture). Use whenever designing, building, redesigning, polishing, critiquing,
  or auditing any user interface, dashboard, landing page, web app, native app, or
  game HUD.
---

# Anti-Slop Design Intelligence & Visual Quality Control

> **Cardinal Delivery Rule:** **Functional completion is NOT design completion.** An application that works correctly in code but looks like a generic AI-generated template (rounded cards everywhere, purple/blue gradients, huge headings with tiny grey subtext, kickers above titles, generic Lucide icons, identical dashboards) has **failed its delivery requirements**.

This skill applies universally across all harnesses and platforms (macOS SwiftUI, Windows .NET/native/web-shell, Web/PWA, iOS/Android/Meta Quest, Godot/Unity, and desktop utilities). Pair it with [harness-engineering](harness engineering checks) (inspect-first architecture review, permanent regression tests, drift checks & honest verification reports), [grandparent-ergonomics](../grandparent-ergonomics/SKILL.md) (The 75-Year-Old Rule & 1-click in-app self-updater), and [macos-app-craft](native platform craft guidelines) (for native macOS & companion desktop apps).

---

## 0. Context & Surface Mode (Before Writing UI Code)

1. **Read existing project truth first:** Look for `PRODUCT.md` and `DESIGN.md` (at repo root or `docs/`). If they exist, read them completely and treat `DESIGN.md` as the single source of truth for palette, type scale, spacing, radii, and forbidden patterns.
   - If missing on a new UI project or full redesign, create them from [PRODUCT.template.md](references/PRODUCT.template.md) and [DESIGN.template.md](references/DESIGN.template.md).
2. **Classify the surface mode** (determines ambition vs. restraint):
   - **Persuade** (landing pages, marketing, pricing): Design is the product; earn attention and action with a distinct visual world.
   - **Operate** (dashboards, editors, tools, settings, utilities): Scanability, speed, consistency, and native/ergonomic clarity outrank decoration.
   - **Read** (docs, articles, guides): Structure for comprehension, generous measure (`65–75ch`), and calm reading rhythm.
   - **Experience** (portfolios, galleries, showcases, games): Let the artifact or world lead from the first viewport; chrome recedes.
3. **Refinement preserves; redesign replaces:**
   - If refining an existing UI, keep its identity, tokens, and working copy unless asked.
   - If redesigning or starting greenfield, establish a fresh art direction rather than polishing a generic template.

---

## 1. Art Direction Before Coding (Anti-Convergence Workflow)

Never jump straight from a prompt to `<div>` cards and Tailwind defaults. Complete this sequence in working notes (and summarize the chosen direction briefly before building):

1. **Physical Scene Sentence:** Write one concrete sentence describing who uses this, where, under what ambient light, and in what mood. *(The scene—not category habit—decides light vs. dark ground and information density.)*
2. **Material Inventory:** List what real assets/data exist (user files, copy, numbers, photography) vs. what is absent (never invent fake testimonials, logos, or metrics).
3. **Name the Rut (and Refuse It):** Write down the obvious template the model would normally emit (e.g., split hero + 3 equal cards + big number row + purple/blue gradient) and explicitly **refuse it**.
   - **Refuse Calibration Clusters** unless explicitly requested by the user:
     - Purple/indigo-to-blue gradients on dark or white grounds
     - Cream paper + high-contrast serif + terracotta
     - Near-black + single neon accent
     - Broadsheet hairlines + italic serif + mono labels
     - Hard-offset neobrutalist shadows (`4px 4px 0`) when the subject is not neobrutalist
     - Category color clichés (blue for SaaS, green for health, pink for beauty)
4. **Study 3+ Real References:** Name 3+ real, professionally designed interfaces or physical artifacts from the product's world and state **what concrete trait** is borrowed from each (rhythm, density, number presentation, material, light).
5. **Propose 2–3 Distinct Directions (Skip Your #1 Habit):** Sketch directions that differ in their leading device (typographic, image-led, or structural), palette origin (tinted neutrals, never raw `#000`/`#fff` or default Tailwind grays), and type voice. Choose one with a reason tied to the user's task, and record it in `DESIGN.md`.

---

## 2. The Craft Floor & Absolute Bans

Load [craft-and-slop-checklist.md](references/craft-and-slop-checklist.md) for the full reference tables. The non-negotiable floor:

- **No Kickers / Eyebrows Above Headings:** Do not put small tracked-uppercase labels above every section heading. Let the heading carry its own weight.
- **No Card-Grid Slop or Nested Cards:** Do not wrap everything in rounded cards with a soft shadow + 1px border, and never nest cards inside cards. Use spacing, alignment, hairlines, and typographic hierarchy to group content.
- **No Gradient Text or Decorative Glass:** Emphasis comes from weight, scale, and contrast—not `bg-clip-text` gradients or gratuitous `backdrop-blur`.
- **No One-Sided Accent Bars:** Avoid the `border-left: 4px solid` colored bar inside rounded boxes. Use a full border, subtle surface tint, or leading icon/label.
- **No Emoji as UI Icons:** Use a consistent, single-weight icon system (or custom SVG geometry). Never use Unicode emoji (`🚀`, `✨`, `⚡`, `📊`) as navigation or button icons.
- **Typography & Numbers:**
  - Body measure `65–75ch`; display tracking never tighter than `-0.04em` (`-0.02em` to `-0.03em` reads cleaner).
  - Use `font-variant-numeric: tabular-nums` on all counters, metrics, prices, and timestamps so numbers never jitter.
  - For Persian/RTL UIs, use clean Persian typography (e.g., Vazirmatn) with generous line-height so diacritics never clip, and full RTL mirroring.
- **Theme the Browser Surfaces:** Style `::selection`, `caret-color`, `:focus-visible` rings, scrollbars, and `text-underline-offset` from the project palette. Leaving raw browser defaults is an instant "assembled by AI" tell.
- **Measured Geometry:** Siblings share one layout container and spacing token (`gap`). Labels and controls align on shared vertical keylines—never nudge single elements by eye.

---

## 3. Platform & Edge-Case Hardening

### A. Mobile-Native Web & Touch Craft (Emil Kowalski)
Whenever building web UI that may be viewed on phones/tablets:
- Gate hover effects behind `@media (hover: hover) and (pointer: fine)` so touch taps never leave sticky hover states.
- Set `html { -webkit-tap-highlight-color: transparent; }` and give every tappable element an explicit `:active` press state and `touch-action: manipulation`.
- Use `100dvh` (app shells) or `100svh` (heroes) instead of `100vh`.
- Keep `<input>` / `<textarea>` / `<select>` font sizes at `>= 16px` on mobile to prevent iOS auto-zoom; **never** use `user-scalable=no` or `maximum-scale=1`.
- Respect notches/home bars with `viewport-fit=cover` + `env(safe-area-inset-*)` and prevent accidental pull-to-refresh hijacking with `overscroll-behavior: none` where appropriate.
- Honor the **75-Year-Old Rule**: `>= 44×44pt` touch targets, `>= 14–16px` readable body text, zero jargon errors.

### B. `break-ui` Worst-Case Data Stress Test
Never validate a layout only with `"Jane Doe"` and `"12 items"`. Test and harden for:
- Long names (`Aleksandra Wiśniewska-Kowalczyk`), 1-letter names (`Jo`), and unbreakable emails (`overflow-wrap: anywhere`).
- Flex/grid text truncation: put `min-width: 0` on text columns and `flex-shrink: 0` on avatars, badges, and trailing action buttons.
- Empty (`0` items), singular (`1 item`, never `1 items`), and huge (`1,000+` items) states—plus missing optional fields (omit cleanly rather than leaving orphaned `—` dashes).

### C. Motion Discipline (`review-animations`)
- **Zero-Idle-Drain:** Never run continuous background timers or idle animations at rest (`0.0%` CPU at idle).
- **Smooth Properties Only:** Animate `transform`, `opacity`, `clip-path`, or `filter`—never `width`, `height`, `top`, `left`, or `transition: all`.
- **Natural Physics:** Use exponential ease-out (`cubic-bezier(0.16, 1, 0.3, 1)` or spring physics) from an already-visible default, keep UI transitions snappy (`150–300ms`), and always honor `prefers-reduced-motion`.

### D. Default App Style — Hovering Multi-Sheet Liquid Glass
Unless a project's `DESIGN.md` or the project explicitly specifies a different visual world (such as a game HUD), adopt this architecture as the default starting direction for apps we design:
- **Hovering separated sheets, zero outer frame:** Two distinct `28pt` continuous rounded translucent glass sheets (navigation sidebar + main workspace) separated by a `14pt` open gap over a transparent window (macOS 26/27 `GlassEffectContainer(spacing: 14)` + `.windowStyle(.hiddenTitleBar)` + `clearTitlebarChrome` + preserved native Full Screen), with zero tacked-on grey top titlebar strip and zero basic outer box behind the sheets.
- **Control-Center floating popovers:** For macOS menu bar panels, use a transparent borderless `NSPanel` so `24–26pt` rounded glass modules, `20pt` quick-action tiles, and `Capsule()` bars hover directly over the desktop wallpaper.
- **Signature brand tint through glass:** Never wash an app out to generic grey — preserve each app's trademark color identity (e.g., an app's rich maroon or slate) through translucent tinted glass, SF Rounded typography, tabular figures, and `Capsule()` controls.
- **Cross-platform carry-over:** On Windows, Web, and Android/Quest, carry the same hovering separated-sheet hierarchy, generous `20–28dp/px` radii, tinted translucent surfaces, and `Capsule`/pill controls as closely as the host OS supports, always at `0.0%` idle CPU.
- **Full-bleed icons:** Always ship opaque full-bleed `.icns` (`hasAlpha: no`) and never call `NSApp.applicationIconImage = ...` at runtime on macOS 26/27 so the Dock icon never gets trapped in a white box.

---

## 4. Visual Inspection & Quality Gate (Mandatory Before Done)

1. **Run the Deterministic Anti-Slop Scanner:**
   ```bash
   python3 ../anti-slop-design/scripts/scan_ui_slop.py <project-path>
   ```
   Fix every `BAN` and address `WARN` findings before shipping.
2. **Inspect the Rendered UI Visually:**
   - Start/open the app or dev server and capture/inspect screenshots at both **mobile (`375px`)** and **desktop (`1280×800`)** (plus dark mode / RTL if supported).
   - Check interactive states: hover, focus-visible, disabled, loading, empty, and error recovery.
   - **Never** declare a UI task complete solely by reading source code or passing a build.
3. **Run the [harness-engineering](harness engineering checks) Gate:**
   - Inspect architecture before edits, turn every discovered UI/logic bug into a permanent regression check, run `script/check_harness.py` and the native test suite across all target platforms (macOS, Windows, Web, Android/Quest), keep docs/versions/implementation aligned, and report both what passed and what still requires manual device testing.

---

## 5. `learn-taste` Feedback Loop

Whenever the user corrects a visual detail, rejects a layout, or prefers one variant over another:
1. Capture the exact rule and **why** (marked *inferred* if he didn't state the reason, and confirm it).
2. Write it into the project's `DESIGN.md` (under `## Learned Taste Rules`) with the date—or if it is a universal improvement, update `../anti-slop-design/` and run `python3 your skill sync script`.

---

## Design Vocabulary Commands

Users or agents can invoke specific modes of this skill by name:
- `init` / `document`: Create `PRODUCT.md` and `DESIGN.md` from the codebase or brief.
- `critique` / `audit`: Read-only heuristic UX, visual hierarchy, accessibility, and slop audit.
- `polish` / `distill`: Tighten spacing, typography, alignment, and remove visual clutter before shipping.
- `bolder` / `quieter`: Push timid template UI toward stronger art direction, or calm over-styled UI.
- `break-ui` / `harden`: Stress-test worst-case data, empty/error states, and responsive breakpoints.
- `mobile-native`: Apply native-feeling touch, viewport, and safe-area polish.
- `review-animations`: Audit motion curves, GPU-only properties, reduced-motion, and idle CPU.
- `learn-taste`: Distill session design corrections into permanent `DESIGN.md` rules.
