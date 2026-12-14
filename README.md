# TOOL-H — Defensive Security Terminal Suite

**AstraQuant Labs | Local-first security diagnostics for Linux and Termux**

TOOL-H is being rebuilt from an experimental Flask utility into a full-screen Textual terminal application for defensive system and web-security diagnostics. The interface uses a dark terminal aesthetic, keyboard navigation, local history, and JSON reports.

> Status: Version 2.0 development branch. This is an active rebuild; review limitations before relying on results. A diagnostic tool cannot guarantee that a system is secure.

## Modules

| Module | Purpose |
|---|---|
| System intelligence | OS, Python, CPU, memory and disk diagnostics |
| Local interfaces | Displays addresses assigned to this device; does not probe other hosts |
| Password analysis | Local quality estimate; submitted value is not saved or logged |
| DNS resolution | Resolves a hostname and reports returned addresses |
| TLS certificate | Inspects certificate validity and negotiated TLS details |
| Web security headers | Checks common HTTP response headers on public destinations |
| History and reports | Stores assessment summaries locally and exports JSON |

Threat-intelligence and dependency-audit integrations are future work, not implemented features.

## Install

Requires Python 3.11 or newer.

```bash
git clone https://github.com/astraquantlabs/tool-h.git
cd tool-h
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
tool-h
```

On Termux, install Python with `pkg install python`, then follow the same virtual-environment steps. Terminal compatibility depends on the terminal emulator and screen size.

## Development checks

```bash
python -m pytest
python -m ruff check .
python -m compileall -q src tests
```

## Data and privacy

- Runs as a local terminal application; no Flask server is started.
- History defaults to `~/.local/share/tool-h/tool-h.sqlite3`.
- Reports are stored in the same local data directory.
- Password input is not recorded in history, reports, or logs.
- No external reputation API is called by this implementation.
- DNS, TLS and HTTP checks contact the hostname entered. Public destinations only are accepted by web/TLS checks.
- Set `TOOL_H_DATA_DIR` to change the local data directory.

## Safety boundaries

Use TOOL-H only on systems and domains you own or are explicitly authorized to assess. It does not provide exploitation, credential attacks, stealth, persistence, or unrestricted port scanning. Local interface inventory is passive. DNS/TLS/HTTP checks are read-only and use per-request timeouts. The web-header checker rejects non-public destination addresses and does not follow redirects.

## Security and contributing

Do not publish secrets, passwords, private IP inventories, or sensitive reports in issues. See SECURITY.md and CONTRIBUTING.md. Add tests for behavior changes and document privacy implications for any external integration.

## License

MIT. See LICENSE.
