# TOOL-H Dual-Mode Interface Design

**Project:** TOOL-H — AstraQuant Labs  
**Target:** Dual-mode beginner and advanced terminal interface  
**Platforms:** Linux and Android Termux  
**Existing framework:** Python, Textual, Rich  
**Current baseline:** TOOL-H 2.1.1

## 1. Objective

Make TOOL-H accessible to people learning defensive cybersecurity while retaining the detailed diagnostics and efficient workflows expected by experienced users.

Both modes must use the same underlying security services. The redesign must not duplicate security logic or weaken existing safeguards.

## 2. Experience modes

### Beginner Mode — Default

- Number-based navigation.
- Clear descriptions of every module.
- Guided input with examples.
- Explain what a check does before running it.
- Explain results in plain English.
- Explain errors and suggest safe next steps.
- Provide Back, Home and Exit navigation.
- Include a first-run tutorial and glossary.

### Advanced Mode

- Direct access to modules.
- Keyboard shortcuts.
- Detailed diagnostic output.
- Technical terminology and metadata.
- JSON report export.
- Less instructional text.

Users can switch modes without losing assessment history.

## 3. Shared modules

Preserve all existing modules:

1. System intelligence
2. Local interfaces
3. Local listening services
4. Password analysis
5. DNS resolution
6. TLS certificate inspection
7. Web security headers
8. Dependency vulnerability audit
9. Self-tests
10. Assessment history
11. JSON report export

## 4. Mobile-first navigation

Beginner navigation must work without arrow-key dependence.

- Numbered choices.
- Clear selection prompts.
- Back and Home actions.
- Short labels that fit narrow screens.
- Graceful handling of invalid input.
- No requirement for a physical keyboard.

Advanced mode retains keyboard shortcuts.

## 5. Assessment workflow

Every beginner assessment follows this sequence:

1. Explain what the tool checks.
2. Explain why the check is useful.
3. Explain what information is required.
4. Show an example of valid input.
5. Request confirmation before consequential or externally connected checks.
6. Run the existing diagnostic service.
7. Explain results and limitations.
8. Offer a safe next step.

## 6. Security and privacy requirements

- Preserve existing public-destination restrictions.
- Preserve DNS-rebinding protections.
- Keep password input masked.
- Never store or log submitted passwords.
- Preserve read-only diagnostic behavior.
- Do not introduce exploitation, brute force, stealth, or unrestricted scanning.
- Clearly disclose external network requests.
- Do not represent unavailable Android diagnostics as successful checks.

## 7. Technical architecture

- Retain the existing Textual framework.
- Separate navigation and presentation from diagnostic services.
- Keep existing service functions reusable by both modes.
- Centralize mode selection and navigation state.
- Reuse existing history and reporting functionality.
- Avoid unnecessary dependencies.
- Preserve compatibility with the supported Python and Termux environments.

## 8. Testing requirements

Add tests for:

- Beginner and advanced mode selection.
- Mode switching.
- Number-based navigation.
- Invalid menu input.
- Back and Home navigation.
- Guided assessment flow.
- Missing or invalid inputs.
- Result explanations.
- Preservation of existing diagnostic behavior.
- Narrow terminal layout and Termux-compatible behavior where testable.

Existing security and service tests must continue passing.

## 9. Acceptance criteria

The redesign is acceptable when:

- A first-time user can navigate without knowing terminal shortcuts.
- A beginner can understand what a module does before using it.
- An experienced user can reach diagnostics efficiently.
- Both modes produce results from the same security services.
- Existing safety and privacy protections remain intact.
- The interface works on narrow Termux screens.
- Automated tests pass.
- Documentation explains both modes and their controls.

## 10. Implementation boundary

This document defines the approved product direction, not permission to weaken safety controls or add offensive security capabilities. Implementation should proceed in small, reviewable steps, with tests written before behavior changes.