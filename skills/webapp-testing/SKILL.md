---
name: webapp-testing
description: Test, inspect, and debug local web applications and Electron apps with Playwright. Use when verifying frontend functionality, running headless or headed browser automation, managing local dev servers, capturing screenshots/traces/console logs, driving `playwright-cli` from the terminal, or executing iterative functional and visual QA loops.
license: Apache-2.0 (see LICENSE.txt and NOTICE.txt)
metadata:
  sources: anthropics-skills/webapp-testing, openai-skills/playwright, openai-skills/playwright-interactive
---

# Web Application Testing

Verify, inspect, and debug web and Electron applications using the Playwright workflow that best fits the task: deterministic Python automation (with managed server lifecycle), fast terminal `playwright-cli` inspection, or persistent `js_repl` interactive QA.

---

## Decision Tree: Choose Your Mode

```text
What does the task need?
├─ Self-contained Python test/verification script or multi-server startup?
│   └─ Use Python Playwright + scripts/with_server.py (Section 1)
│
├─ Quick interactive terminal browsing, snapshots, form fills, or trace capture?
│   └─ Use Terminal CLI via scripts/playwright_cli.sh (Section 2)
│
└─ Iterative code-edit → reload → functional + visual QA loop, or Electron desktop app?
    └─ Use Persistent Interactive QA via js_repl (Section 3 & references/interactive-qa.md)
```

---

## 1. Python Playwright & Server Lifecycle (`scripts/with_server.py`)

Use [scripts/with_server.py](scripts/with_server.py) as a black-box runner to start one or more local servers, wait for ports to accept connections, run your Playwright script, and tear servers down cleanly. Run `--help` first if unsure of flags.

**Single server:**
```bash
python scripts/with_server.py --server "npm run dev" --port 5173 -- python your_automation.py
```

**Multiple servers (backend + frontend):**
```bash
python scripts/with_server.py \
  --server "cd backend && python server.py" --port 3000 \
  --server "cd frontend && npm run dev" --port 5173 \
  -- python your_automation.py
```

### Reconnaissance-Then-Action Pattern
Never guess selectors on dynamic JS apps before hydration completes:
1. Launch Chromium (`sync_playwright()`, `headless=True`) and navigate to the target (or `file://` path for static HTML).
2. Wait for settled state: `page.wait_for_load_state('networkidle')`.
3. Inspect rendered state first: capture a screenshot, list locators (`page.locator('button').all()`), or read `page.content()`.
4. Execute interactions using discovered `role=`, `text=`, ID, or CSS selectors, then assert and close the browser.

**Examples to adapt:**
- [examples/element_discovery.py](examples/element_discovery.py) — discover buttons, links, and inputs on a rendered page
- [examples/static_html_automation.py](examples/static_html_automation.py) — automate local HTML via `file://` URLs
- [examples/console_logging.py](examples/console_logging.py) — capture console errors/logs during automation

---

## 2. Terminal Browser Automation (`scripts/playwright_cli.sh`)

Drive a real browser directly from the shell via `playwright-cli` (no global install needed when `npx` is available; wrapper uses `npx --yes --package @playwright/cli playwright-cli`).

```bash
export PWCLI="scripts/playwright_cli.sh"
"$PWCLI" --help
```

### Snapshot-Driven Loop
1. Open the URL (`--headed` when visual inspection helps): `"$PWCLI" open http://127.0.0.1:5173 --headed`
2. Snapshot to get element refs (`e1`, `e2`, ...): `"$PWCLI" snapshot`
3. Act using refs from the latest snapshot: `"$PWCLI" fill e1 "user@example.com"`, `"$PWCLI" click e3`, `"$PWCLI" press Enter`
4. Re-snapshot after navigation, modal/menu toggles, tab switches, or DOM changes (refs go stale quickly).
5. Capture evidence or diagnostics: `screenshot`, `console warning`, `network`, `tracing-start` / `tracing-stop`.

**Guardrails:**
- Isolate concurrent flows with `--session <name>` (or `PLAYWRIGHT_CLI_SESSION`).
- Prefer explicit CLI commands over `eval`/`run-code` unless inspecting computed state.
- Keep captured artifacts contained (e.g., `output/playwright/` or `/tmp/`) rather than cluttering repo roots.
- Full command reference: [references/cli.md](references/cli.md)
- Practical workflows & troubleshooting: [references/workflows.md](references/workflows.md)

---

## 3. Persistent Interactive & Visual QA (`js_repl` / Electron)

For multi-iteration UI debugging, responsive desktop+mobile checks, or Electron desktop apps, keep a single Playwright `browser` / `electronApp` session alive in `js_repl` so you reload pages instead of restarting the browser on every edit.

Read [references/interactive-qa.md](references/interactive-qa.md) for the complete `js_repl` bootstrap cells, Web/Mobile/Native-window/Electron session cells, CSS-scaled screenshot normalization helpers, viewport-fit numeric checks, and cleanup cell.

### Core QA Discipline
1. **Shared QA Inventory:** Before testing, list every user requirement, implemented control/mode switch, state transition, user-visible claim, and 2+ off-happy-path edge cases. Both functional and visual QA must cover this inventory.
2. **Functional QA (Real Input):** Exercise flows with real keyboard/mouse/touch events (`evaluate()` does not count as signoff input). Test full toggle cycles (initial → changed → back to initial) and a 30–90s exploratory pass.
3. **Visual QA (Separate Pass):** Inspect the initial viewport before scrolling, post-interaction states, in-transition states, densest realistic states, and minimum supported viewport. Fail signoff on any clipping, occlusion, overlap, weak contrast, or broken layering—screenshots overrule numeric scroll metrics.
4. **Reload vs. Relaunch:** Reload existing pages for renderer-only changes; relaunch Electron for main-process/preload/startup changes. Always run the cleanup cell before finishing.
