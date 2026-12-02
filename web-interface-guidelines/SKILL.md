---
name: web-interface-guidelines
description: >-
  Use when building or reviewing web UI, or auditing a page, files, or a diff
  against universal web interface guidelines (interactions, animation, layout,
  content, forms, performance, design). Doctrine: native semantics first;
  keyboard everywhere with visible unobscured focus; URL is state and links are
  real links; animate only transform and opacity, honor reduced motion, never
  transition: all; design every state; don't fight the browser.
---
# Web Interface Guidelines

Interfaces succeed because of hundreds of choices. This is a living, non-exhaustive list of those decisions, harvested from [Vercel Labs' Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines). Most guidelines are framework-agnostic; some are specific to React/Next.js.

This skill is based on three agent-ready sources in that repo: the full `README.md` (canonical wording below), `AGENTS.md` (MUST/SHOULD/NEVER condensation), and `command.md` (the review command, including output format). The repo itself has no `SKILL.md`. A thinner official skill, `web-design-guidelines` in [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills), bundles only `command.md`. This skill keeps the universal README rules (Vercel's brand-specific copywriting preferences are left out) and adds the review-command checks that the README does not spell out.

**Doctrine:** native semantics first, ARIA second; keyboard works everywhere and focus is never hidden or covered; the URL is state and links are real links; animate only `transform` and `opacity`, honor `prefers-reduced-motion`, and never `transition: all`; design every state (empty, error, loading, unsaved, very long content); don't fight the browser (zoom, paste, autofill, scroll, overscroll).

## When to Use

Use this when building or reviewing web UI, or when auditing a page, a set of files, or a diff against these guidelines. Typical triggers: implementing a new screen or component, reviewing a UI change, checking accessibility, motion, forms, or performance, or asking to "review this UI" / "check this against the Web Interface Guidelines."

## Procedure

When **building**, apply the rules as you write. Don't leave compliance for a later review pass.

When **auditing** a page, a set of files, or a diff:

1. Identify the surface (paths, a glob, the current diff, or a running page). If none is given, ask which files or review the current change.
2. Read the files (and inspect the rendered UI when the issue depends on layout, focus, motion, or overflow).
3. Check against every rule in this skill, including the review-command additions and the anti-patterns list.
4. Output concise, high-signal findings in the format below. Sacrifice grammar for brevity. No preamble.
5. State the issue and its location. Skip explanation unless the fix is non-obvious. Passing files get `✓ pass`.

### Output format

Group by file. Use `file:line` (clickable in VS Code). Terse findings.

```text
## src/Button.tsx

src/Button.tsx:42 - icon button missing aria-label
src/Button.tsx:18 - input lacks label
src/Button.tsx:55 - animation missing prefers-reduced-motion
src/Button.tsx:67 - transition: all → list properties

## src/Modal.tsx

src/Modal.tsx:12 - missing overscroll-behavior: contain
src/Modal.tsx:34 - "..." → "…"

## src/Card.tsx

✓ pass
```

## Guidelines

The rules below are the README guidelines, kept close to verbatim and grouped in the README's own categories.

## Interactions

- **Keyboard works everywhere.** All flows are keyboard-operable & follow the [WAI-ARIA Authoring Patterns](https://www.w3.org/WAI/ARIA/apg/patterns/).
- **Clear focus.** Every focusable element shows a visible, unobscured focus ring. Prefer `:focus-visible` over `:focus` to avoid distracting pointer users. Set `:focus-within` for grouped controls. Sticky headers, footers, banners, & overlays never cover the focused element.
- **Manage focus.** Use focus traps, move & return focus according to the [WAI-ARIA Patterns](https://www.w3.org/WAI/ARIA/apg/patterns/).
- **Match visual & hit targets.** Exception: if the visual target is < 24px, expand its hit target to ≥ 24px. On mobile, the minimum size is 44px.
- **Mobile input size.** `<input>` font size is ≥ 16px on mobile to prevent iOS Safari auto-zoom/pan on focus. Or set `<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1" />`.
- **Respect zoom.** Never disable browser zoom.
- **Hydration-safe inputs.** Inputs must not lose focus or value after hydration.
- **Don’t block paste.** Never disable paste in `<input>` or `<textarea>`.
- **Loading buttons.** Show a loading indicator & keep the original label.
- **Minimum loading-state duration.** If you show a spinner/skeleton, add a short show-delay (~150–300 ms) & a minimum visible time (~300–500 ms) to avoid flicker on fast responses. The `<Suspense>` component in React does this automatically.
- **URL as state.** Persist state in the URL so share, refresh, Back/Forward navigation work e.g., [nuqs](https://nuqs.dev).
- **Optimistic updates.** Update the UI immediately when success is likely; reconcile on server response. On failure, show an error & roll back or provide Undo.
- **Ellipsis for further input & loading states.** Menu options that open a follow-up e.g., "Rename…" & loading/processing states e.g., "Loading…", "Saving…", "Generating…" end with an ellipsis.
- **Confirm destructive actions.** Require confirmation or provide Undo with a safe window.
- **Prevent double-tap zoom on controls.** Set `touch-action: manipulation`.
- **Tap highlight follows design.** Set `webkit-tap-highlight-color`.
- **Design forgiving interactions.** Controls minimize finickiness with generous hit targets, clear affordances, & predictable interactions, e.g., [prediction cones](https://x.com/JohnPhamous/status/1657083267299028992).
- **Tooltip timing.** Delay the first tooltip in a group; [subsequent peers have no delay](https://x.com/emilkowalski_/status/1962500739336462340).
- **Overscroll behavior.** Set `overscroll-behavior: contain` intentionally e.g., in modals/drawers.
- **Desktop rubber-banding.** To [suppress rubber-band bounce](https://x.com/witsdev/status/2105095515817861298), set [`overscroll-behavior: none`](https://developer.mozilla.org/en-US/docs/Web/CSS/overscroll-behavior) on `<html>` inside `@media (pointer: fine)`. Keep page overscroll defaults on coarse-pointer devices to preserve mobile pull-to-refresh. [`pointer`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/pointer) describes the primary input, so test hybrid touch devices separately. `none` also disables scroll chaining & native swipe navigation.
- **Scroll positions persist.** Back/Forward restores prior scroll.
- **Autofocus for speed.** On desktop screens with a single primary input, autofocus. Rarely autofocus on mobile because the keyboard opening can cause layout shift.
- **No dead zones.** If part of a control looks interactive, it should be interactive. Don’t leave users guessing where to interact.
- **Deep-link everything.** Filters, tabs, pagination, expanded panels, anytime `useState` is used.
- **Clean drag interactions.** Disable text selection & apply [`inert`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/inert) (which prevents interaction) while an element is dragged so selection/hover don't occur simultaneously.
- **Gestures have alternatives.** Every drag, swipe, pinch, or path-based action also works with a [tap/click control & keyboard](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html) unless the gesture is essential.
- **Links are links.** Use `<a>` or `<Link>` for navigation so standard browser behaviors work (Cmd/Ctrl+Click, middle-click, right-click to open in a new tab). Never substitute with `<button>` or `<div>` for navigational links.
- **Announce async updates.** Use polite aria-live for toasts & inline validation.
- **Locale-aware keyboard shortcuts.** Internationalize keyboard shortcuts for non-QWERTY layouts. Show platform-specific symbols.

## Animations

- **Honor `prefers-reduced-motion`.** Provide a reduced-motion variant.
- **Implementation preference.** Prefer CSS, avoid main-thread JS-driven animations when possible.
  - Preference: CSS > Web Animations API > JavaScript libraries e.g., [motion](https://www.npmjs.com/package/motion).
- **Compositor-friendly.** Prioritize GPU-accelerated properties (`transform`, `opacity`) & avoid properties that trigger reflows/repaints (`width`, `height`, `top`, `left`).
- **Necessity check.** Only animate when it clarifies cause & effect or when it adds deliberate delight e.g., [the northern lights](https://x.com/JohnPhamous/status/1831380516509278561).
- **Easing fits the subject.** Choose easing based on what changes (size, distance, trigger).
- **Interruptible.** Animations are cancelable by user input.
- **Input-driven.** Avoid autoplay except for muted, non-essential loops. Automatically playing motion lasting [>5 seconds](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html) alongside other content has pause, stop, or hide controls.
- **Correct transform origin.** Anchor motion to where it “physically” starts.
- **Never `transition: all`.** Explicitly list only the properties you intend to animate (typically `opacity`, `transform`). `all` can unintentionally animate layout-affecting properties causing jank.
- **Cross-browser SVG transforms.** Apply CSS transforms/animations to `<g>` wrappers & set
  `transform-box: fill-box; transform-origin: center;`. Safari historically had bugs with transform-origin on SVG & grouping avoids origin miscalculation.

## Layout

- **Optical alignment.** [Adjust ±1px](https://x.com/JohnPhamous/status/1760444698857230360) when perception beats geometry.
- **Deliberate alignment.** Every element aligns with something intentionally whether to a grid, baseline, edge, or optical center. No accidental positioning.
- **Balance contrast in lockups.** When text & icons sit side by side, adjust weight, size, spacing, or color so they don’t clash. For example, a thin-stroke icon may need a bolder stroke next to medium-weight text.
- **Responsive coverage.** Verify on mobile, laptop, & ultra-wide. For ultra-wide, zoom out to 50% to simulate.
- **Respect safe areas.** Account for notches & insets with [safe-area variables](https://developer.mozilla.org/en-US/docs/Web/CSS/env).
- **No excessive scrollbars.** Only render useful scrollbars; fix overflow issues to prevent unwanted scrollbars. On macOS set ["Show scroll bars" to "Always"](https://support.apple.com/guide/mac-help/change-appearance-settings-mchlp1225/mac#:~:text=or%20status%20bars.-,Show%20scroll%20bars,-Scroll%20bars%20appear) to test what Windows users would see.
- **Let the browser size things.** Prefer flex/grid/intrinsic layout over measuring in JS. Avoid layout thrash by letting CSS handle flow, wrapping, & alignment.

## Content

- **Inline help first.** Prefer inline explanations; use tooltips as a last resort.
- **Stable skeletons.** Skeletons mirror final content exactly to avoid layout shift.
- **Accurate page titles.** `<title>` reflects the current context.
- **No dead ends.** Every screen offers a next step or recovery path.
- **All states designed.** Empty, sparse, dense, & error states.
- **Typographic quotes.** Prefer curly quotes (“ ”) over straight quotes (" ").
- **Avoid widows/orphans.** Tidy rag & line breaks.
- **Tabular numbers for comparisons.** Use `font-variant-numeric: tabular-nums` or a monospace font.
- **Redundant status cues.** Don’t rely on color alone; include text labels.
- **Icons have labels.** Convey the same meaning with text for non-sighted users.
- **Don’t ship the schema.** Visual layouts may omit visible labels, but accessible names/labels still exist for assistive tech.
- **Use the ellipsis character.** `…` over three periods `...`.
- **Anchored headings.** Set `scroll-margin-top` for headers when linking to sections.
- **Resilient to user-generated content.** Layouts handle short, average, & very long content.
- **Locale-aware formats.** Format dates, times, numbers, delimiters, & currencies for the user’s locale.
- **Prefer language settings over location.** Detect language via `Accept-Language` header & `navigator.languages`. Never rely on IP/GPS for language.
- **Shield verbatim content from translation.** Wrap brand names, product names, code tokens, & technical identifiers with `translate="no"` so browser auto-translate leaves them intact.
- **Accessible content.** Set accurate names (`aria-label`), hide decoration (`aria-hidden`) & verify in the [accessibility tree](https://developer.chrome.com/blog/full-accessibility-tree).
- **Icon-only buttons are named.** Provide a descriptive `aria-label`.
- **Semantics before ARIA.** Prefer native elements (`button`, `a`, `label`, `table`), before `aria-*`.
- **Headings & skip link.** Hierarchical `<h1–h6>` & a “Skip to content” link.
- **Accessible media.** [Caption speech & meaningful sounds](https://www.w3.org/WAI/media/av/), provide transcripts for audio-only content, & describe essential visual information. Decorative media is hidden from assistive tech; media controls are keyboard-operable.
- **Non-breaking spaces for glued terms.** Use a non-breaking space `&nbsp;` to keep units, shortcuts & names together: `10 MB` → `10&nbsp;MB`, `⌘ + K` → `⌘&nbsp;+&nbsp;K`, `Acme SDK` → `Acme&nbsp;SDK`. Use `&#x2060;` for no space.

## Forms

- **Enter submits.** When a text input is focused, Enter submits if it's the only control. If there are many controls, apply to the last control.
- **Textarea behavior.** In `<textarea>`, ⌘/⌃+Enter submits; Enter inserts a new line.
- **Labels everywhere.** Every control has a `<label>` or is associated with a label for assistive tech.
- **Label activation.** Clicking a `<label>` focuses the associated control.
- **Submission rule.** Keep submit enabled until submission starts; then disable during the in-flight request, show a spinner, & include an idempotency key.
- **Don’t block typing.** Even if a field only accepts numbers, allow any input & show validation feedback. Blocking keystrokes entirely is confusing because the user gets no explanation.
- **Don’t pre-disable submit.** Allow submitting incomplete forms to surface validation feedback.
- **No dead zones on controls.** Checkboxes & radios avoid dead zones; the label & control share a single generous hit target.
- **Error placement.** Show errors next to their fields; on submit, focus the first error.
- **Autocomplete & names.** Set `autocomplete` & meaningful `name` values to enable autofill.
- **Spellcheck selectively.** Disable for emails, codes, usernames, etc.
- **Correct types & input modes.** Use the right `type` & `inputmode` for better keyboards & validation.
- **Placeholders signal emptiness.** End with an ellipsis.
- **Placeholder value.** Set placeholder to an example value or pattern e.g., `+1 (123) 456-7890` & `sk-012345679…`
- **Unsaved changes.** Warn before navigation when data could be lost.
- **Password managers & 2FA.** Ensure compatibility & allow pasting one-time codes.
- **Don’t trigger password managers for non-auth fields.** For inputs like “Search” avoid reserved names (e.g., password), use `autocomplete="off"` or a specific token like `autocomplete="one-time-code"` for OTP fields.
- **Text replacements & expansions.** Some input methods add trailing whitespace. The input should trim the value to avoid showing a confusing error message.
- **Windows `<select>` background.** Explicitly set `background-color` & `color` on native `<select>` to avoid dark-mode contrast bugs on Windows.

## Performance

- **Device/browser matrix.** Test iOS Low Power Mode & macOS Safari.
- **Measure reliably.** Disable extensions that add overhead or change runtime behavior.
- **Track re-renders.** Minimize & make re-renders fast. Use [React DevTools](https://react.dev/learn/react-developer-tools) or [React Scan](https://react-scan.com/).
- **Throttle when profiling.** Test with CPU & network throttling.
- **Minimize layout work.** Batch reads/writes; avoid unnecessary reflows/repaints.
- **Network latency budgets.** `POST/PATCH/DELETE` complete in <500ms.
- **Keystroke cost.** Prefer uncontrolled inputs; make controlled loops cheap.
- **Large lists.** Virtualize large lists e.g., [virtua](https://github.com/inokawa/virtua) or [content-visibility: auto](https://web.dev/articles/content-visibility).
- **Preload wisely.** Preload only above-the-fold images; lazy-load the rest.
- **No image-caused CLS.** Set explicit image dimensions & reserve space.
- **Preconnect to origins.** Use `<link rel="preconnect">` for asset/CDN domains (with crossorigin when needed) to reduce DNS/TLS latency.
- **Preload fonts.** For critical text to avoid flash & layout shift.
- **Subset fonts.** Ship only the code points/scripts you use via unicode-range (limit variable axes to what you need) to shrink size.
- **Don’t use the main thread for expensive work.** Move especially long tasks to [Web Workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API) to avoid blocking interaction with the page.
- **Video over animated GIF.** Prefer `<video autoplay muted loop playsinline>` for looping animation. [Modern video is typically much smaller than GIF](https://web.dev/articles/replace-gifs-with-videos). Provide a still alternative & honor `prefers-reduced-motion`.
- **Safari video-as-image.** For short, non-essential loops, add an [H.264 MP4 source to `<picture>`](https://developer.apple.com/documentation/webkit/delivering-video-content-for-safari#Use-MP4-Video-Instead-of-Animated-GIFs). Safari renders the video through its image pipeline; other browsers use the still fallback. Gate the MP4 source with `prefers-reduced-motion`. Use `<video>` when users need playback controls or the animation conveys essential information.

## Design

- **Layered shadows.** Mimic ambient + direct light with at least two layers.
- **Crisp borders.** Combine borders & shadows; semi-transparent borders improve edge clarity.
- **Nested radii.** Child radius ≤ parent radius & concentric so curves align.
- **Hue consistency.** On non-neutral backgrounds, tint borders/shadows/text toward the same hue.
- **Accessible charts.** Use color-blind-friendly palettes.
- **Minimum contrast.** Prefer [APCA](https://apcacontrast.com/) over [WCAG 2](https://webaim.org/resources/contrastchecker/) for more accurate perceptual contrast.
- **Interactions increase contrast.** `:hover`, `:active`, `:focus` have more contrast than rest state.
- **Browser UI matches your background.** Set `<meta name="theme-color" content="#000000">` to [align the browser’s theme color with the page background](https://x.com/JohnPhamous/status/1816160187839107342).
- **Set the appropriate color-scheme.** Style the `<html>` tag with `color-scheme: dark` in dark themes so that scrollbars and other device UI have proper contrast.
- **Text anti-aliasing & transforms.** Scaling text can change smoothing. Prefer animating a wrapper instead of the text node. If artifacts persist set `translateZ(0)` or `will-change: transform` to promote to its own layer.
- **Avoid gradient banding.** Fading content to dark colors using css masks can cause banding. [Background images can be used instead](https://x.com/JohnPhamous/status/1724491202148675590).

## Review-command additions

These checks appear in `command.md` and/or `AGENTS.md` but are not fully spelled out in the README. Use them when auditing.

- Never `outline: none` / `outline-none` without a visible focus replacement (`:focus-visible` ring or equivalent).
- Images need `alt` (or `alt=""` if decorative). Decorative icons need `aria-hidden="true"`. Form controls need a `<label>` or `aria-label`.
- Custom interactive elements that are not native `<button>` / `<a>` need keyboard handlers. Prefer native semantics so this is unnecessary.
- Text containers must handle long content with `truncate`, `line-clamp-*`, or `break-words`. Flex children need `min-w-0` to allow truncation.
- Handle empty states: don't render broken UI for empty strings or arrays.
- Headings should use `text-wrap: balance` or `text-pretty` to avoid widows.
- Inputs with `value` need `onChange` (or use `defaultValue` for uncontrolled). Guard date/time rendering against server/client hydration mismatch. Use `suppressHydrationWarning` only where it is truly needed.
- Buttons and links need a `hover` state. Interactive states (`:hover`, `:active`, `:focus`) should increase contrast over the rest state.
- Detect language via `Accept-Language` / `navigator.languages`, not IP or GPS (also in the README's locale rule; included here as an explicit audit check).

## Anti-patterns

Flag these on sight (from the review command):

- `user-scalable=no` or `maximum-scale=1` disabling zoom
- `onPaste` with `preventDefault`
- `transition: all`
- `outline-none` without focus-visible replacement
- Inline `onClick` navigation without `<a>`
- `<div>` or `<span>` with click handlers (should be `<button>`)
- Images without dimensions
- Large arrays `.map()` without virtualization
- Form inputs without labels
- Icon buttons without `aria-label`
- Hardcoded date/number formats (use `Intl.*`)
- `autoFocus` without clear justification
- Animated GIF when compressed video is suitable
- Gesture-only action without tap/click and keyboard alternative

## Pitfalls

- **Zoom conflict in the source.** The README's "Mobile input size" rule offers `maximum-scale=1` on the viewport meta as an alternative to a ≥16px input font size. The next README rule, and both agent-ready files, say never disable browser zoom. Follow the stricter rule: use font-size ≥16px on mobile inputs and never set `user-scalable=no` or `maximum-scale=1`.
- **`pointer: fine` is the primary input.** Desktop rubber-band suppression (`overscroll-behavior: none` on `<html>` inside `@media (pointer: fine)`) also disables scroll chaining and native swipe navigation. Keep coarse-pointer page defaults so mobile pull-to-refresh still works, and test hybrid touch laptops separately.
- **Hydration and controlled inputs.** A `value` without `onChange` will warn and can drop keystrokes. Don't lose focus or values after hydration. Prefer uncontrolled inputs; if controlled, keep the keystroke path cheap.
- **iOS focus zoom is not fixed by disabling zoom.** Use ≥16px input font size. Disabling zoom fails accessibility and is an anti-pattern in the review command.
- **Focus can be visually correct and still fail.** Sticky headers, banners, and overlays must not cover the focused element. Use `:focus-visible`, not `:focus`, so pointer users aren't distracted. Never remove `outline` without a replacement.
- **Links vs buttons.** Navigation must use `<a>` / `<Link>` so Cmd/Ctrl-click, middle-click, and "open in new tab" work. Actions use `<button>`. A `<div onClick>` is neither.
- **Loading indicators that flicker.** If you show a spinner or skeleton, delay showing it (~150–300 ms) and keep it visible for a minimum time (~300–500 ms). React `<Suspense>` does this automatically.
- **The official `web-design-guidelines` skill is a subset.** Auditing only against `command.md` will miss README-only rules such as minimum loading-state duration, locale-aware shortcuts, font subsetting, and Web Workers for expensive work.

## Verification

- Every README rule in Interactions, Animations, Layout, Content, Forms, Performance, and Design is present in this skill, close to verbatim (115 first-level rules). The Vercel-specific Copywriting section and the Vercel-only "brand resources from the logo" rule are intentionally omitted.
- Review-command additions, anti-patterns, and the `file:line` output format are present.
- Keyboard path, visible unobscured focus, and hit targets (≥24px, mobile ≥44px) hold on the surface under review.
- Zoom is not disabled; mobile inputs are ≥16px; paste is not blocked; password managers and one-time-code paste work.
- `prefers-reduced-motion` is honored; only `transform`/`opacity` are animated; `transition: all` is absent; compositor-unfriendly layout props are not animated.
- Stateful UI is reflected in the URL; Back/Forward restores scroll; navigation uses real links.
- Forms have labels, inline errors that receive focus on submit, and a submit button that stays enabled until the request starts.
- Images have explicit dimensions; large lists (>50 items) are virtualized; above-the-fold images are preloaded and the rest are lazy-loaded.
- Contrast meets APCA (preferred) or at least a solid perceptual standard; status is not color-only; icon-only buttons have `aria-label`.
- Long and empty content do not break layout (`min-w-0`, truncation or wrapping, empty states).
- Destructive actions require confirmation or offer Undo.
- Audit output, when this skill is used for review, follows the `file:line` format with no preamble.

## Source

- Guidelines: https://github.com/vercel-labs/web-interface-guidelines
- Commit: `434b7f91364665f2f733b310ec54809bf8f37937` (Monday, Oct 5, 2026, 4:49 PM ET)
- Files: `README.md`, `AGENTS.md`, `command.md`
- Official companion skill: https://github.com/vercel-labs/agent-skills (`web-design-guidelines`, pinned to the same commit's `command.md`)
- License: MIT, Copyright (c) 2025 Vercel Labs. Include that notice when copying substantial portions.
