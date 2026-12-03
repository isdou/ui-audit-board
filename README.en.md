# UI Audit Board

[中文](README.md) | English

**Turn AI UI reviews, design comparisons, and post-fix verification into a single offline Figma-style canvas.**

When iterating on UI with an AI agent, writing code is rarely the bottleneck. The real friction is explaining *which* element looks off in plain text, juggling scattered screenshots across chat turns, losing track of which decisions were approved, and discovering that a "fixed" issue was never visually verified.

**UI Audit Board** is a lightweight Agent Skill and standalone HTML board generator. It places real baseline captures, design references, improvement proposals, and verified post-fix screenshots side by side on a zoomable offline canvas—so you can click numbered pins, decide on every issue, export structured feedback, and verify the next round with real captures.

![UI Audit Board canvas preview](docs/preview.png)

---

## Why UI Audit Board?

| Friction in chat-based UI reviews | How UI Audit Board solves it |
| :--- | :--- |
| Endless screenshots in chat and vague descriptions like "the second button on the top right" | **Coordinate-anchored pins**: Every issue is pinned directly onto the screenshot with a numbered marker showing location, impact, and proposal |
| Baseline screens, design references, and after captures scattered across folders and tabs | **Side-by-side comparison per page**: View baseline capture, design reference, proposal, and verified after capture in one aligned row |
| Agents forget earlier decisions or accidentally touch components you asked to keep | **Structured per-issue decisions**: Choose *Apply*, *Keep*, or *Revise* with notes, then export a feedback JSON keyed by stable IDs |
| Agents claim an issue is "fixed" without proving it actually rendered properly | **Evidence-gated status**: An issue cannot be marked `fixed` without both a real `after` capture and a result summary—otherwise it stays `verify` |
| Hosting a review app or uploading internal screens to cloud tools is overkill or restricted | **Single-file & offline-first**: Built with Python 3 standard library only; embeds images into one self-contained `.html` file you can open locally |

---

## Key Features

### 1. Figma-Style Offline Review Canvas
- **Smooth pan & zoom**: Scroll to pan, pinch or `Ctrl / Cmd + scroll` to zoom, hold `Space` to drag, or nudge with arrow keys on desktop and mobile.
- **Grouped page catalog & minimap**: Navigate pages grouped by module in the sidebar (with shareable `#pageId` URL anchors) and jump across large boards via the bottom-right minimap.
- **Zero dependencies**: Requires only Python 3 standard library. Screenshots are embedded directly into the HTML for effortless local viewing and sharing.

### 2. Multi-Version Side-by-Side Comparison
Each page panel grows with your review cycle while keeping the same visual frame of reference:
- **Baseline (`before`)**: Real runtime screenshot paired with capture environment, user role, and viewport metadata in the sidebar.
- **Design Reference (`reference`)**: Optional visual reference screenshot with a clickable source link.
- **Proposal (`proposal`)**: Either a visual mockup image or structured per-issue proposal cards, plus an optional external design link (`designUrl`).
- **Verified After (`after`)**: Real runtime screenshot after changes land, with optional `afterX` / `afterY` pin coordinates when layout shifts.

### 3. Pinned Annotations, Decisions & Verifiable Follow-Up
- **Click to inspect**: Click any numbered pin on a screenshot, a proposal card, or an item in the issue list to open the side inspector with current behavior, proposed change, and actual result.
- **Decide item by item**: Mark each issue as **Apply** (`apply`), **Keep** (`keep`), or **Revise** (`revise`), and add free-text notes. Progress is automatically cached in your browser.
- **Export feedback JSON**: Export `<boardId>-feedback.json` in one click so the next agent turn follows your exact `pageId` + `issueId` decisions.
- **Strict verification states**: Issues track cleanly across `open`, `verify`, `keep`, and `fixed`. The generator enforces that `fixed` requires a matching `after` screenshot and a non-empty `result`.

### 4. Three-Stage Iterative Workflow
Reuse the same `boardId`, page IDs, and issue IDs across rounds—only updating changed pages and adding real captures:

```text
1. Baseline Audit              2. Proposal Comparison              3. Fix Verification
Real captures + pinned    ──▶  Side-by-side refs/proposals    ──▶  Implement approved items
issues on canvas               + per-issue decisions (JSON)        + verify with after captures
```

### 5. Portable Review Bundles & isdou Theme Integration
- Pass `--bundle <boardId>.ui-audit.json` to emit a self-contained portable bundle containing captures, reference links, and all issue metadata.
- **isdou themes** with review import support can load the bundle directly under **UI Asset Library → Review** (`UI 资产库 → 审阅`).
- When handing off to coding agents, pass the `<boardId>.ui-audit.json` file link instead of pasting raw base64 image payloads into chat context.

---

## Quick Start

### Option 1: Install as an Agent Skill (Recommended)

Clone this repository into your Agent Skills client directory (for example, Codex):

```bash
git clone https://github.com/isdou/ui-audit-board.git ~/.codex/skills/ui-audit-board
```

> Back up any local customizations first if you already have a skill with the same name.

Once installed, prompt your agent for the exact stage you need:

- **Baseline audit**: *"Use `ui-audit-board` to capture our core pages, pin layout and UX issues, and deliver the initial baseline review board."*
- **Compare proposals**: *"Use `ui-audit-board` to review these pages, propose visual fixes side by side, and generate a review board."*
- **Apply & verify fixes**: *"Implement the approved items from my exported `feedback.json`, keep everything marked unchanged, and refresh the board with real after screenshots."*

### Option 2: Build Directly from the CLI

Prepare your screenshots and `review.json` following the [Manifest Reference](references/manifest.md), then run (Python 3):

```bash
python3 scripts/build_board.py review.json \
  --output ui-audit.html \
  --bundle project.ui-audit.json
```

- `--output`: Path for the standalone offline HTML canvas (defaults to `ui-audit.html` next to `review.json`).
- `--bundle` *(optional)*: Export a self-contained `.ui-audit.json` bundle for the UI Asset Library or agent handoff.

Supports **PNG, JPEG, and WebP** captures. Open `ui-audit.html` in any browser to start reviewing.

---

## Canvas Controls

| Action | Shortcut / Gesture |
| :--- | :--- |
| Pan canvas | Scroll / hold `Space` + drag / middle-mouse drag / bottom Pan button / Arrow keys |
| Horizontal scroll | `Shift + scroll` |
| Zoom canvas | `Ctrl / Cmd + scroll` (or trackpad pinch) / `+`, `-` keys |
| Quick fit | `1` fits current page comparison / `0` fits the entire board |
| Inspect & decide | Click any numbered pin or issue row to open the inspector and record decisions |
| Dismiss panels | `Esc` closes the inspector, sidebar drawer, or pan mode |

---

## Good to Know

- **Scrub sensitive data before sharing**: Both the generated `.html` board and `.ui-audit.json` bundle embed screenshots inline as base64. Check your captures for credentials or private business data before sharing externally.
- **Export feedback before moving files**: Decisions are stored in browser `localStorage` keyed by `boardId`. Export `feedback.json` before switching devices, relocating the HTML file, or regenerating over it.

---

## Documentation

- [Manifest Format & Update Guide](references/manifest.md) *(in Chinese)*
- [Agent Skill Instructions](SKILL.md) *(in Chinese)*
