# TOOL-H Dual-Mode Interface Implementation Plan

> **For agentic workers:** Use the host's available task-by-task implementation workflow. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace TOOL-H's crowded single-screen menu with a responsive Beginner-first guided interface and an efficient Advanced interface while preserving the same defensive diagnostic services.

**Architecture:** Keep all existing `tool_h.services` functions as the only diagnostic implementation. Introduce a small UI state/navigation layer and presentation helpers, while `ToolHApp` remains the Textual application entry point. Persist the selected interface mode in the existing SQLite database through a separate preferences table; do not alter or delete assessment-history rows.

**Tech Stack:** Python 3.11+, Textual, Rich, SQLite, pytest, pytest-asyncio/Textual's built-in app test pilot if already available (do not add a dependency solely for UI tests).

## Global Constraints

- Beginner Mode is the first-run default.
- Beginner Mode provides number-based navigation, clear module descriptions, guided input, plain-English result explanations, safe next steps, first-run tutorial, glossary, and Back/Home/Exit navigation.
- Advanced Mode provides direct module access, keyboard shortcuts, detailed diagnostics and metadata, and JSON report export.
- Both modes call the same existing diagnostic service functions; no duplicated security logic.
- Switching modes must not delete, reset, or migrate assessment history.
- Preserve public-destination restrictions and DNS-rebinding protections in the existing network services.
- Password input remains masked, local-only, and excluded from history, logs, and JSON reports.
- Keep diagnostic behavior read-only. Do not add exploitation, brute force, stealth, persistence, credential theft, or unrestricted scanning.
- Clearly disclose externally connected checks before running them in Beginner Mode.
- Do not report unavailable Android diagnostics as successful checks.
- Keep Textual and the current minimal dependency set; do not add a web dashboard or unnecessary dependencies.
- Keep the interface usable on narrow Android Termux terminals and without arrow-key navigation in Beginner Mode.
- Preserve existing modules: system intelligence, local interfaces, local listening services, password analysis, DNS resolution, TLS inspection, web security headers, dependency audit, self-tests, history, JSON export, and clear output.
- Use test-first development, small reviewable commits, and retain current repository conventions.

---

### Task 1: Add persistent interface-mode state and navigation model

**Files:**
- Create: `src/tool_h/ui/__init__.py`
- Create: `src/tool_h/ui/state.py`
- Modify: `src/tool_h/storage.py`
- Modify: `src/tool_h/app.py`
- Test: `tests/test_ui_state.py`
- Test: `tests/test_storage.py` (extend existing file if present; otherwise create it)

**Interfaces:**
- `InterfaceMode`: string enum with `BEGINNER = "beginner"` and `ADVANCED = "advanced"`.
- `NavigationState`: dataclass containing `mode: InterfaceMode`, `page: str`, and `return_page: str | None`.
- `HistoryStore.get_preference(key: str, default: str | None = None) -> str | None`.
- `HistoryStore.set_preference(key: str, value: str) -> None`.
- `ToolHApp` loads the stored mode at startup and defaults to Beginner when no valid saved mode exists.

- [ ] **Step 1: Add focused failing tests**

Test that:
1. A fresh database returns the supplied default for a missing preference.
2. A saved mode preference survives constructing a second `HistoryStore` instance.
3. Invalid stored mode values resolve to Beginner at the application state boundary.
4. Switching mode changes only the preference; previously recorded assessment rows remain unchanged.
5. Navigation state starts at the Beginner home page and can represent a nested page plus its return page.

- [ ] **Step 2: Verify the relevant failure**

Run: `python -m pytest tests/test_ui_state.py tests/test_storage.py -q`

Expected: the new imports/methods or assertions fail because mode state and preference persistence do not exist yet.

- [ ] **Step 3: Implement the minimum behavior**

Add a separate SQLite `app_preferences(key TEXT PRIMARY KEY, value TEXT NOT NULL)` table in `HistoryStore` initialization. Implement parameterized preference reads and upserts. Do not reuse or rewrite the `assessments` table. Add the enum/dataclass and a small state transition API for changing page, returning to the prior page, going home, and switching mode. Accept only the two enum values; malformed stored values fall back to Beginner without crashing. Wire `ToolHApp` startup to load the mode.

- [ ] **Step 4: Verify the focused pass**

Run: `python -m pytest tests/test_ui_state.py tests/test_storage.py -q`

Expected: all new state and persistence tests pass; history rows are byte-for-byte equivalent at the decoded-record level before and after a mode change.

- [ ] **Step 5: Run the affected integration check**

Run: `python -m pytest -q`

Expected: all existing storage and service tests remain green.

- [ ] **Step 6: Commit the passing deliverable**

```bash
git add src/tool_h/ui/__init__.py src/tool_h/ui/state.py src/tool_h/storage.py src/tool_h/app.py tests/test_ui_state.py tests/test_storage.py
git commit -m "feat: persist TOOL-H interface mode"
```

### Task 2: Build the Beginner home, tutorial, and guided assessment flow

**Files:**
- Create: `src/tool_h/ui/beginner.py`
- Create: `src/tool_h/ui/guidance.py`
- Modify: `src/tool_h/app.py`
- Test: `tests/test_beginner_ui.py`
- Test: `tests/test_guidance.py`

**Interfaces:**
- `MODULE_GUIDES`: mapping from the existing module action IDs to a title, purpose, required input description, example input where applicable, external-request disclosure, result explanation, and safe next-step text.
- `explain_result(action: str, payload: object) -> list[str]`: converts known result shapes into plain-language explanation lines without changing the payload.
- `BeginnerScreen`: Textual screen/container builder that emits numbered choices and guided prompts; it receives the shared app callbacks rather than invoking diagnostic services itself.
- `ToolHApp.run_module(action: str, target: str = "", password: str = "")`: shared dispatcher used by both UI modes.

- [ ] **Step 1: Add focused failing tests**

Test that:
1. Every preserved module except UI-only actions has a guide entry.
2. The guide for DNS, TLS, web headers, and dependency audit clearly discloses external requests before execution.
3. Password guidance states that the value is masked, processed locally, and not saved.
4. Numbered selection maps each displayed number to exactly one action.
5. Empty required target input produces a plain-language validation message and does not invoke a service.
6. Result explanations cover representative success, unavailable-platform, empty-result, and error payloads without falsely claiming a clean security state.
7. A user can navigate Beginner home → module explanation → input prompt → confirmation → result → Home using number-based choices and without arrow keys.

- [ ] **Step 2: Verify the relevant failure**

Run: `python -m pytest tests/test_beginner_ui.py tests/test_guidance.py -q`

Expected: tests fail because the guide registry, explanation helper, and guided screen do not exist.

- [ ] **Step 3: Implement the minimum behavior**

Create a numbered Beginner home menu with concise labels that fit narrow screens. Each module opens an explanation page before requesting input. Target-based checks show an example and require explicit confirmation before making network requests; dependency audit also displays its advisory-database network disclosure. Validate missing input before dispatch. Password analysis uses only the existing masked input widget, clears the field after assessment, and passes only derived metrics to history/reporting. Results display a plain-language explanation, limitations, and a safe next step while retaining the original technical payload for history/export. Add a short first-run tutorial and searchable or browsable glossary entries for terms used by the existing modules. Provide visible Back, Home, and Exit controls. The shared dispatcher invokes the existing service functions and retains current exception boundaries; it must never log raw password input.

- [ ] **Step 4: Verify the focused pass**

Run: `python -m pytest tests/test_beginner_ui.py tests/test_guidance.py -q`

Expected: all guide, confirmation, validation, explanation, navigation, and password-privacy tests pass.

- [ ] **Step 5: Run the affected integration check**

Run: `python -m pytest -q`

Expected: Beginner UI tests and all existing service/security tests pass; network services retain their current public-destination and DNS-rebinding behavior.

- [ ] **Step 6: Commit the passing deliverable**

```bash
git add src/tool_h/ui/beginner.py src/tool_h/ui/guidance.py src/tool_h/app.py tests/test_beginner_ui.py tests/test_guidance.py
git commit -m "feat: add guided beginner interface"
```

### Task 3: Add Advanced interface and safe mode switching

**Files:**
- Create: `src/tool_h/ui/advanced.py`
- Modify: `src/tool_h/app.py`
- Modify: `src/tool_h/ui/state.py`
- Test: `tests/test_advanced_ui.py`
- Test: `tests/test_mode_switching.py`

**Interfaces:**
- `AdvancedScreen`: Textual screen/container builder that displays direct module actions, target/password fields only when relevant, technical output, history, and export controls.
- `ToolHApp.switch_mode(mode: InterfaceMode) -> None`: persists the selected mode and replaces the visible interface without recreating `HistoryStore` or clearing `last_result`.
- `ToolHApp.render_result(action: str, payload: object) -> None`: shared result presentation entry point; Beginner adds explanations, Advanced displays the detailed payload.

- [ ] **Step 1: Add focused failing tests**

Test that:
1. Advanced mode exposes all existing diagnostic actions and history/export controls.
2. Keyboard shortcuts for quit and refresh remain available in Advanced Mode.
3. Switching Beginner → Advanced → Beginner preserves assessment history and the last report.
4. Both modes call the same dispatcher and service function for a given action.
5. Advanced output includes the detailed payload; Beginner output includes the explanation and limitations.
6. Password values are absent from captured output, history, and exported report in both modes.
7. A narrow terminal can render each mode without requiring a horizontal scroll to reach the main navigation actions.

- [ ] **Step 2: Verify the relevant failure**

Run: `python -m pytest tests/test_advanced_ui.py tests/test_mode_switching.py -q`

Expected: tests fail because the Advanced screen and mode-switch behavior do not exist.

- [ ] **Step 3: Implement the minimum behavior**

Build Advanced Mode as a direct-action layout using the same module action IDs and shared dispatcher as Beginner Mode. Keep detailed JSON-like diagnostic output, assessment history, and JSON export available. Preserve existing `q` and `r` bindings and add only shortcuts that do not conflict with Textual input focus. Add an always-visible mode switch in both modes. Switching changes the rendered screen and stored preference only; it must not reconstruct the history database, clear the current result, or rerun a diagnostic. Use responsive vertical stacking at narrow widths and avoid a fixed-width side menu on mobile.

- [ ] **Step 4: Verify the focused pass**

Run: `python -m pytest tests/test_advanced_ui.py tests/test_mode_switching.py -q`

Expected: all Advanced access, shortcut, shared-dispatch, privacy, responsive-layout, and history-preservation tests pass.

- [ ] **Step 5: Run the affected integration check**

Run: `python -m pytest -q`

Expected: all tests pass with both modes enabled; no diagnostic service behavior changes.

- [ ] **Step 6: Commit the passing deliverable**

```bash
git add src/tool_h/ui/advanced.py src/tool_h/app.py src/tool_h/ui/state.py tests/test_advanced_ui.py tests/test_mode_switching.py
git commit -m "feat: add advanced TOOL-H interface"
```

### Task 4: Document controls and verify release compatibility

**Files:**
- Modify: `README.md`
- Modify: `src/tool_h/app.py` only if integration fixes are required by tests
- Test: `tests/test_app_integration.py`
- Test: existing service/security test suite

**Interfaces:**
- Documented first-run behavior: Beginner Mode opens by default; selected mode is remembered in the existing TOOL-H data database.
- Documented controls: numbered Beginner navigation, Back/Home/Exit, mode switch, Advanced keyboard shortcuts, and report export location.
- Documented limitations: Android may not expose detailed interface addresses or listener/process metadata without optional `psutil`; unavailable diagnostics must be labeled unavailable.

- [ ] **Step 1: Add focused failing integration tests**

Test app startup with a fresh data directory, startup with a saved Advanced preference, fallback from a malformed preference, successful navigation to each module category, and clean shutdown. Assert the app starts without invoking network checks automatically and without changing existing assessment rows.

- [ ] **Step 2: Verify the relevant failure**

Run: `python -m pytest tests/test_app_integration.py -q`

Expected: integration assertions fail for missing mode-aware startup/navigation until the final wiring is complete.

- [ ] **Step 3: Complete integration and documentation**

Wire startup, mode switching, tutorial first-run detection, glossary navigation, shared dispatch, result rendering, and export into the final Textual app. Update README module and usage sections to explain both modes and include concise Termux controls. Keep the current install extras and dependency list unchanged. Do not claim physical Android device verification; state only the automated compatibility evidence actually obtained.

- [ ] **Step 4: Verify the focused pass**

Run: `python -m pytest tests/test_app_integration.py -q`

Expected: startup, preference loading, safe defaults, navigation, and shutdown tests pass.

- [ ] **Step 5: Run complete quality checks**

Run:
```bash
python -m pytest
python -m ruff check .
python -m compileall -q src tests
```

Expected: all tests pass, Ruff reports no findings, and compileall exits successfully. Manually run the Textual app at a narrow terminal width where a real terminal is available; record Android/Termux as unverified unless tested on-device.

- [ ] **Step 6: Commit the passing deliverable**

```bash
git add README.md src/tool_h/app.py tests/test_app_integration.py
git commit -m "docs: document TOOL-H dual-mode interface"
```

---

## Product and implementation decisions

- **Default mode:** Beginner on first launch. This is fixed by the approved specification.
- **Mode persistence:** Remember the last selected mode in SQLite; this is the implementation recommendation and does not modify assessment history.
- **First-run tutorial:** Show automatically only when no tutorial-completion preference exists; allow users to reopen it from Beginner home and the glossary/help area.
- **External checks:** Require a clear confirmation in Beginner Mode before DNS, TLS, web-header, and dependency-advisory requests. Advanced Mode retains direct access but keeps the existing safety restrictions and visible network disclosures.
- **Password handling:** Never persist raw input. Clear the masked field immediately after assessment, including when the assessment raises an exception.
- **UI test strategy:** Use Textual's app test pilot and pytest. If the installed Textual version lacks a required test helper, test the navigation/state and rendering functions independently rather than adding a runtime dependency.
- **Responsive layout:** Prefer vertical layouts and compact numbered choices below a narrow-width breakpoint; do not rely on arrow keys for Beginner navigation.

## Unresolved external behavior

No product decision blocks implementation. One terminal-specific behavior will be verified empirically during Task 4: the exact layout breakpoint at which Textual should switch from side-by-side to stacked panels. Choose the breakpoint from measured rendering at common narrow widths (including 80 columns and a smaller Termux width), and record the resulting value in the implementation and tests.
