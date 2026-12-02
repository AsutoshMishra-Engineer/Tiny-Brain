---
version: 1.0
name: Tiny Brains Editorial Calm
description: >
  A quiet, document-like assistant interface. Ink-on-paper contrast, hairline borders,
  pill controls, a serif voice for headings and a crisp sans for reading. One small,
  daily-changing accent used only as a signal, never as decoration.
implementation: web/theme.css (tokens + components), hooks in web/index.html
colors:
  light:
    primary: "#141413"        # ink: body text, icons, strongest actions (send, primary buttons)
    secondary: "#5f5e5a"      # supporting copy, utility labels, inactive icons
    muted: "#8d8b85"          # placeholders, timestamps, disclaimer
    neutral: "#fafaf8"        # page canvas (warm off-white)
    surface: "#ffffff"        # composer, menus, chips, raised controls
    muted-surface: "#f2f1ed"  # hover fills, user bubble, selected rows
    border: "#e6e4de"         # hairlines
    border-strong: "#cfccc4"  # hover and focus outlines
    code-bg: "#f6f5f2"
    error: "#d92d20"
    accent: "daily colour"    # --color-tertiary: focus ring, brand dot, active marks only
  dark:
    primary: "#ecebe6"
    secondary: "#a6a49d"
    muted: "#7c7a74"
    neutral: "#131312"
    surface: "#1c1c1a"
    muted-surface: "#242422"
    border: "#2e2d2a"
    border-strong: "#45433e"
    code-bg: "#181816"
typography:
  sans: "Inter, system-ui stack"          # all UI and all reading text
  serif: "Newsreader, Georgia"            # brand name, answer headings (###), modal titles
  mono: "ui-monospace stack"              # code
  scale:
    answer-heading: { family: serif, size: 21px, weight: 500, lineHeight: 28px, tracking: -0.01em }
    answer-subhead: { family: sans,  size: 15px, weight: 600 }
    body-reading:   { family: sans,  size: 16px, weight: 400, lineHeight: 27px, tracking: -0.01em }
    body-user:      { family: sans,  size: 15.5px, lineHeight: 24px }
    label:          { family: sans,  size: 13px, weight: 500-600 }
    caption:        { family: sans,  size: 12px, weight: 400, color: muted }
rounded: { sm: 6px, md: 10px, lg: 16px, xl: 24px, full: 9999px }
spacing: { xs: 4px, sm: 8px, md: 16px, lg: 24px, xl: 40px, message-gap: 28px, reading-width: 760px }
motion: { duration: 150-220ms, easing: "cubic-bezier(.2,.7,.2,1)", message-enter: "fade + 4px rise", reduced-motion: "all off" }
components:
  header:        { height: ~54px, background: "canvas 82% + blur", border: "hairline only after scroll" }
  icon-button:   { size: 34px, rounded: full, border: hairline, color: secondary }
  user-pill:     { height: 34px, rounded: full, background: surface }
  assistant-msg: { container: none (text on canvas), avatar: 28px round mark, name: "13px/600 ink", actions: "ghost pills, 72% opacity, full on hover" }
  user-msg:      { bubble: muted-surface, rounded: 22px, padding: "10px 18px", maxWidth: "80%", align: right, no avatar, no label }
  composer:      { rounded: 26px, background: surface, border: hairline, shadow: soft, focus: "border-strong + 4px accent ring at 12%" }
  send-button:   { size: 38px, rounded: full, background: ink, icon: canvas colour }
  chip:          { height: 34px, rounded: full, surface fill, hairline, 13px ink text }
  code-block:    { rounded: 14px, header: muted tint, mono 13.5px/1.6 }
  drawer:        { background: canvas, rows: "rounded md, 14px", active row: muted-surface }
  modal:         { rounded: 24px, padding: 28px, inputs: "44px, rounded 12px", primary: "44px ink pill" }
---

# Tiny Brains Editorial Calm

## Intent
Tiny Brains should feel like reading a well-set page that answers back. The interface
borrows the best habits of leading assistants and merges them into one system:

- **Calm, monochrome contrast** for speed and focus: ink on a warm paper canvas, a single
  strong action colour (ink), almost no chrome.
- **An editorial serif voice** for the brand and for answer headings, so explanations read
  like notes from a good teacher.
- **Utility-first density** in the drawer, chips and code blocks: hairline borders, compact
  rows, consistent 8 px rounding on structure and full rounding on actions.
- **A soft, conversational composer**: one large rounded field, tools tucked inside, the send
  button a solid ink circle.
- **One signal colour**: the daily accent appears only as the brand dot, focus ring and active
  marks, so the page stays quiet while still changing a little every day.

## Rules
1. Whitespace carries hierarchy. Messages are separated by 28 px, the reading column is 760 px.
2. Assistant answers are never boxed. Text sits on the canvas; only code and media get containers.
3. User messages are soft pills on the right, with no avatar and no "You" label.
4. Headings inside answers use the serif at regular-to-medium weight, never bold sans.
5. Depth comes from hairlines and tone, not shadows. Shadows are soft and only on the composer,
   menus and modals.
6. Every interactive control is a pill or a 10-16 px rounded rectangle. No sharp corners.
7. Hover changes are subtle (fill or border tone). No gradients, glow or bouncing.
8. Focus is always visible: a 2 px outline mixed from the accent and ink.
9. Accessibility: 44 px touch targets in modals, 34-38 px elsewhere, WCAG AA text contrast,
   reduced-motion turns all animation off.
10. Mobile: assistant avatar hidden, action labels hidden (icons only), user bubble up to 88 %.

## Do and don't
- Do keep labels in sentence case; don't use all caps except tiny overlines.
- Do use ink for the one most important action per view; don't add coloured buttons.
- Do keep icons line-based and monochrome; don't use emoji as UI.
- Don't add new brand colours, background images or heavy blur.

## Master prompt (for any agent building or extending the UI)
> Build the Tiny Brains chat UI in the "Editorial Calm" system defined in docs/DESIGN.md and
> implemented in web/theme.css. Use only the CSS variables listed there (never raw hex values in
> markup). Assistant answers render on the canvas without cards; user messages are right-aligned
> muted pills; the composer is one 26 px rounded surface with an ink circular send button.
> Headings in answers use the serif; all reading text uses the sans at 16/27. Separate surfaces
> with hairline borders, keep shadows soft and rare, make every control a pill or softly
> rounded, show a visible focus ring, honour prefers-reduced-motion, and keep the daily accent
> limited to small signals. Preserve all existing element IDs and JavaScript hooks
> (tb-msg, tb-msg-ai, tb-msg-user, tb-bubble, tb-avatar, tb-msg-name, tb-msg-actions,
> tb-composer, tb-send, tb-mic, tb-header, tb-main, tb-disclaimer).
