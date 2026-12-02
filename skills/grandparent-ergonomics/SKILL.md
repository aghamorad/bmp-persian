---
name: grandparent-ergonomics
description: Enforce the 75-Year-Old Rule across all user interfaces, user flows,
  error handling, and cloud/model onboarding. Every app must be so intuitive,
  forgiving, high-contrast, and effortlessly usable that a 75-year-old Iranian grandparent
  can operate it immediately without confusion, while still catering to power users
  with seamless 1-click cloud deployments and assisted paste integrations. Use whenever
  designing, evaluating, refactoring, or polishing user interfaces, copywriting, onboarding
  flows, settings menus, error states, or user documentation.
---

# The 75-Year-Old Rule (Universal Ergonomic Accessibility)

> **Core Mandate**: "Every app we make should be even easy for 75-year-olds to use. That's always our purpose, no matter the age, no matter what the app basically. It should be as easy to use for older people as more tech-savvy people."

This rule is a standing design contract across all applications, websites, utilities, and tools built on this machine.

---

## 1. Zero Configuration on First Launch (Out-of-the-Box Magic)

1. **Immediate utility**: The application must perform its primary function on launch without requiring account creation, API key entry, terminal setup, or configuration toggling.
2. **Fail-safe defaults**: If an online server or external model is unreachable, the app must gracefully, silently degrade to a fast local/deterministic fallback rather than halting or flashing an error.
3. **No empty-state voids**: Never show a blank, mysterious screen. Provide warm, welcoming guidance that demonstrates what the app does before the user types a single character.

---

## 2. Senior-Friendly Tactile & Visual Ergonomics

1. **Generous Touch Targets**: Every button, pill, tab, and interactive element must have a minimum tactile target of **$44 \times 44$ pt** (ideally $\ge 48$ pt on mobile screens) with clear visual padding.
2. **High Readability Typography**:
   - Use high-contrast font pairings with legible Persian typography (e.g. Vazirmatn).
   - Base text size $\ge 14\text{--}16$ pt; secondary hints $\ge 12$ pt. Never use microscopic 9 pt or 10 pt text for critical instructions.
3. **Immediate Tactile Feedback**: Every interactive touch must acknowledge the user: hover/active states, clear loading animations (with human Persian explanations, e.g. «در حال آماده‌سازی متن…»), and visible completion badges.

---

## 3. Human-First Persian Copywriting (No Tech Slop)

1. **Zero Technical Intimidation**:
   - Never display raw stack traces, JSON blobs, or unvarnished HTTP error codes (`401`, `502`, `ECONNREFUSED`).
   - Use clear Persian analogies. For example:
     - An **API Key** is explained as: «کلید رایگان اتصال — مانند کارت عضویت رایگان برای استفاده از هوش مصنوعی».
     - A **Cloudflare Worker** is explained as: «سرور ابری شخصی — یک دستیار آنلاین اختصاصی که بدون مصرف باتری گوشی کار می‌کند».
2. **Reassuring Tone**: Reassure the user that their data is safe, their phone won't run out of storage, and they cannot break the app by clicking around.

---

## 4. One-Click Assisted Onboarding for Cloud & APIs

When an app offers advanced Bring-Your-Own-API (BYO-API) or Bring-Your-Own-Cloud options (e.g. Google Gemini, Groq, Cloudflare Workers, Ollama):

1. **1-Click Deep Links**:
   - Provide a direct button that launches the exact external creation page in the browser (e.g. Google AI Studio API key creation or Cloudflare Deploy). Never tell an older user to "navigate to developer console, find section X, and generate token Y".
2. **1-Tap Clipboard Paste (`navigator.clipboard.readText()`)**:
   - Older users often struggle with long-press menus, selection handles, and copying long alphanumeric tokens.
   - Always place a prominent **«📋 چسباندن از حافظه (Paste)»** button directly next to token/URL input fields.
3. **Auto-Sanitization**:
   - Automatically strip surrounding quotes, trailing slashes, whitespace, and accidental newlines from pasted keys or URLs.
4. **1-Tap Connection Verification**:
   - Provide an instant **«⚡ بررسی اتصال»** button that verifies connectivity and immediately returns a friendly, unambiguous green confirmation: «✓ اتصال با موفقیت برقرار شد؛ آماده استفاده».
5. **Always Provide a "Reset to Defaults" Button**:
   - Users should feel free to experiment knowing they can revert back to the safe, hosted defaults with a single tap.

---

## 5. Cursor-Aware Persian Typing & Keyboard Ergonomics

Persian typing has unique structural challenges that disproportionately frustrate older users, children, and non-technical writers:

1. **The Missing Half-Space (نیم‌فاصله `\u200c`)**:
   - On most standard mobile and physical keyboards, the zero-width non-joiner is either completely hidden behind symbol layers or absent entirely (especially on Windows/Mac without custom layout maps).
   - **Mandatory Pattern**: Always dock a prominent, dedicated **`[نیم‌فاصله]`** button directly on the editor toolbar.
2. **One-Tap Persian Punctuation**:
   - Provide direct buttons for Persian quotation marks (`« »`), Persian comma (`،`), semicolon (`؛`), question mark (`؟`), and period (`.`). Never force older users to cycle through secondary keyboard menus just to place a Persian comma or quote.
3. **Strict Cursor-Aware Insertion**:
   - Never append inserted symbols naively to the end of the text string.
   - Always read `selectionStart` and `selectionEnd` from the active input element, splice the character at the exact cursor position, and advance the cursor forward:
     ```ts
     const start = el.selectionStart
     const end = el.selectionEnd
     const next = val.substring(0, start) + char + val.substring(end)
     setInput(next)
     requestAnimationFrame(() => {
       el.focus()
       el.setSelectionRange(start + char.length, start + char.length)
     })
     ```
4. **On-Screen Soft Keyboard Drawer**:
   - For users on desktop/laptop computers without Persian key stickers, or elderly users who hunt-and-peck with one finger, provide an on-screen virtual Persian keyboard with extra-large tactile keys ($\ge 44\text{--}48$ px) and high visual contrast.
5. **Two-Tier Keyboard Integration**:
   - **Tier 1 (In-App)**: Docked toolbar and soft keyboard drawer built into the web/PWA interface (works instantly on every browser, tablet, and operating system without requiring system permissions).
   - **Tier 2 (System-Wide Extension)**: Native iOS/Android keyboard extension (`UIInputViewController` on iOS) that exposes the app's assistant inside third-party apps (WhatsApp, Telegram, Notes) with a dedicated Magic Edit button.

---

## 6. Zero-Bloat and 100% Client-Side Privacy Guarantee

To ensure elderly and security-conscious users feel 100% safe:

1. **Zero External Tracking or Telemetry**:
   - Absolutely no Google Analytics, Facebook Pixels, Sentry beacons, or third-party monitoring scripts. Zero device fingerprinting.
2. **Device-Only Secret Storage**:
   - User API keys (Gemini, Groq) must remain strictly in the user's browser `localStorage` on their physical hardware.
   - Keys must never be sent to our servers; requests must travel directly from the client to the provider endpoint over TLS 1.3.
3. **Purely Static Client Architecture**:
   - Export applications as static frontends (`output: 'export'`). Eliminating server-side runtimes eliminates server vulnerabilities, SSR cache poisoning, and backend credential leaks.
4. **Offline Graceful Degradation (Never Crash)**:
   - Network dropouts or API quota limits must never strand the user on a frozen screen. Always bundle a local/deterministic fallback engine so basic features continue to function seamlessly offline.

---

## 7. The 1-Click Cloudflare Deploy Recipe

When providing users with a private, unlimited Cloudflare Worker backend:
1. **Automated Deploy URL**:
   ```html
   https://deploy.workers.cloudflare.com/?url=https://github.com/<owner>/<repo>/tree/main/<worker-path>
   ```
2. **Repository Prerequisites**: The worker subfolder must contain a clean `wrangler.toml` (with binding definitions like `[ai] binding = "AI"`) and `package.json`.
3. **Onboarding UX**:
   - Explain the worker in warm Persian metaphors («سرور ابری شخصی شما»).
   - Provide a 1-click launcher opening Cloudflare Deploy.
   - Show a 3-step visual instruction card.
   - Provide a **`[📋 چسباندن از حافظه]`** button using `navigator.clipboard.readText()`.
   - Provide a **`[⚡ آزمایش اتصال]`** button that sends a probe and returns a comforting green confirmation badge.

---

## 8. High-Contrast Neo-Brutalism & Sensory Clarity

A frequent trap of "modern AI" interfaces is low-contrast minimalism: subtle gray-on-white text, faint 1px borders, blurred shadows, and tiny rounded pills that older eyes with presbyopia, astigmatism, or cataracts cannot parse.

1. **Definite Physical Borders (Zero Ambiguity)**:
   - Use thick, crisp borders ($3\text{--}4$ px solid black) rather than faint semi-transparent borders. Users must immediately see the boundary of every card, button, and input field without squinting.
2. **Hard Offset Shadows Without Blur**:
   - Blurred shadows (`box-shadow: 0 10px 20px rgba(0,0,0,0.08)`) create visual haze and look like screen smudges to older eyes.
   - Use crisp, directional hard offset shadows (`4px 4px 0px #000` or `6px 6px 0px #000`). This simulates real physical paper sheets and stamped cards resting on a desk.
3. **Square & Crisp Geometry**:
   - Rounded pills compress text and reduce available hit surface. Square corners (`border-radius: 0`) maximize readable width and button clickable area.
4. **Immediate Zero-Latency Motion**:
   - Avoid floaty, slow easing animations ($300\text{--}500$ ms) that make an interface feel sluggish or cause visual disorientation.
   - Physical state changes (hover lift, press depression) should be immediate ($0$ s) and crisp, matching the physical sensation of pressing a typewriter or arcade key.
5. **Auditory & Tactile Reassurance**:
   - Pair visual clicks with gentle Web Audio acoustic feedback (wooden tap, brass click, fountain pen scritch) to give immediate multisensory confirmation that an action was registered.

---

## 9. Senior Confirmation & Navigation Ergonomics

Complex technical apps frequently intimidate older users through defensive typing prompts and nested windows. The 75-Year-Old Rule requires strict adherence to forgiving, reassuring interactions:

1. **Eliminate Hostile Action-Typing Prompts**:
   - Never force an older user to type exact developer strings such as `clean`, `uninstall`, `delete`, or `QUARANTINE` to confirm a destructive action. This causes severe cognitive friction, anxiety about making a spelling mistake, and keyboard confusion.
   - **Mandatory Pattern**: Accept a universal, forgiving **"ok"** (case-insensitive) for any confirmation, and always accompany the text box with a prominent **1-tap "Fill 'ok'" button** so the user doesn't even need to touch the keyboard if they prefer not to.

2. **Unified Workspace Navigation (Never "Windows Inside Windows")**:
   - Ancillary tools, studios, or sub-engines (e.g. ancillary tools or sub-engines) must never be presented as miniature modal windows trapped inside the main window, with redundant inner sidebars or second-level "Back" buttons.
   - Older users become quickly disoriented when multiple navigation bars or nested scrolling regions compete for focus.
   - Always expand workspace tools to fill the primary window space, eliminate inner back buttons when the main sidebar is accessible, and use single-tier segmented tabs across the top header.

3. **"What Does the App Recommend?" Advisory Cards**:
   - When presenting technical system diagnostics (e.g., file permissions, launch agents, dangling network sockets), never expect a non-technical senior to evaluate raw paths.
   - Always provide a prominent **"What does the app recommend?"** advisory that delivers an immediate plain-language translation of why an item is flagged, whether it is safe to heal, and a 1-tap automated repair button.

4. **Effortless Bulk Toggling**:
   - Never force an older user to click dozens of tiny individual checkboxes.
   - Provide clear, large toolbar actions:
     - `Select Safe`: Selects only items verified 100% safe to clean.
     - `Select All Shown`: Selects all visible items in the current filter.
     - `Untick All`: Clears all selections in 1 click.

---

## 10. The "75 / 35" Dual-Mode Pattern & Couch Phone QR Companion

1. **Simple (75) and Advanced (35) in One App**:
   - Place a top segmented `Simple (75)` / `Advanced (35)` switcher that defaults to `Simple` on launch.
   - **`Simple (75)`** automatically discovers the target device on Wi-Fi (never requiring an IP address to be typed on the happy path), summarizes health in plain language, states a one-line safety guarantee ("Installs missing apps and fixes sleep settings. Your existing apps and data stay untouched."), and offers **one primary action button**.
   - **`Advanced (35)`** reveals model/architecture-matched per-item controls, non-destructive disable/restore toggles, and full hardware/kernel diagnostics without cluttering the default view.
2. **Senior-Friendly Means Calm Editorial Clarity, Never Emoji Slop**:
   - Simplicity for a 75-year-old comes from clear hierarchy, generous hit targets ($\ge 44\text{--}48$ pt), honest sentences, and zero jargon — never from childish copy, neon gradients, or sprinkling emojis onto every button and heading.
4. **Zero-Typing Phone Couch Companion (`CIQRCodeGenerator`)**:
   - When an app controls a living-room or network device (such as an Android TV / Mi Box), embed a local Wi-Fi web companion (`http://<Mac-LAN-IP>:<port>`) and render a scannable **QR Code** (`CIQRCodeGenerator`) inside the Mac app so anyone on the couch can point their phone camera at the screen and get the same `Simple (75)` setup button and a tactile remote on their phone.
5. **Plain-English 1-Click In-App Self-Updater (Never Say "New Commit", Never Send Users to GitHub)**:
   - Never display developer jargon such as `"New commit"`, `"SHA"`, `"HEAD"`, or a 7-character git hash in any user-facing update prompt.
   - Say **"A new update is ready"** / **"Update available"** in a visible pop-up with **Update Now** and **Later**.
   - **True in-app install & relaunch:** Clicking **Update Now** must download the exact matching platform archive from `releases/latest` inside the app, verify its SHA-256 against `SHA256SUMS.txt`, extract and verify the new binary/bundle, atomically swap the running app via a detached helper with automatic rollback on failure (`apply-update.cmd` on Windows, `apply-update.sh` with `xattr -dr com.apple.quarantine` on macOS), and relaunch automatically — never sending a 75-year-old to a GitHub Releases webpage to manually unzip files.
6. **Back Every Ergonomic Guarantee with [harness-engineering](harness engineering checks)**:
   - Across macOS, Windows, Web, and mobile apps, turn every recurring ergonomic or update failure (version comparison bugs, SHA-256 parser mismatches, broken `onclick` escaping, missing guided-tutorial labels, unprotected delete/quarantine paths) into a permanent unit test and `script/check_harness.py` drift guard so senior-friendly reliability never silently regresses.



