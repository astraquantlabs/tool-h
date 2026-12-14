# TOOL-H — Defensive Security Terminal Suite

**AstraQuant Labs | Local-first security diagnostics for Linux and Termux**

TOOL-H is a full-screen Textual terminal application for defensive system and web-security diagnostics. It uses a dark terminal interface, keyboard navigation, local history, and JSON reports.

> **Status:** Version 2.1.1. This is a defensive assessment aid, not a guarantee that a system is secure. Review findings and limitations before relying on them.

## Modules

| Module | Purpose |
|---|---|
| System intelligence | OS, Python, CPU, memory and disk diagnostics |
| Local interfaces | Displays interface names and, when supported, assigned addresses |
| Local listening services | Lists sockets already listening on this device and associated process metadata |
| Password analysis | Local quality estimate; input is masked and never saved or logged |
| DNS resolution | Resolves a hostname and reports returned addresses |
| TLS certificate | Inspects certificate validity and negotiated TLS details |
| Web security headers | Checks common HTTP response headers on public destinations |
| Dependency audit | Optional pip-audit check for known Python package advisories |
| Self-tests | Runs TOOL-H's local pytest suite when development dependencies are installed |
| History and reports | Stores assessment summaries locally and exports JSON |

## Install on Android with Termux

TOOL-H supports Termux on Android devices that can run the Termux app and its supported Python environment. Install Termux from a trusted, maintained distribution source. Android/Termux installations do not require psutil; TOOL-H uses Python's standard library for system, memory, CPU, disk, and interface-name diagnostics. Detailed per-interface addresses and local listener/process inventory are limited without psutil.

```bash
pkg update
pkg install python git
git clone https://github.com/astraquantlabs/tool-h.git
cd tool-h
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,security]"
tool-h
```

If you already cloned TOOL-H, update it instead:

```bash
cd ~/tool-h
git pull origin main
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,security]"
tool-h
```

## Install on Linux desktop

For full interface addresses and listener/process inventory, install the optional desktop extra:

```bash
python -m pip install -e ".[desktop,dev,security]"
tool-h
```

For a minimal runtime install, use `python -m pip install -e .`. The `security` extra enables the dependency audit; the `dev` extra enables the self-test module.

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
- Password input is masked, processed locally, and not recorded in history or reports.
- The dependency audit contacts vulnerability advisory services when explicitly selected.
- DNS, TLS and HTTP checks contact the hostname entered. Public destinations only are accepted for web/TLS checks.
- Local listening-service inventory reads this device's socket table; it does not probe other devices.
- Set `TOOL_H_DATA_DIR` to change the local data directory.

## Safety boundaries

Use TOOL-H only on systems and domains you own or are explicitly authorized to assess. TOOL-H does not provide exploitation, credential attacks, stealth, persistence, brute force, or unrestricted port scanning. Network checks are read-only and use timeouts. The web-header checker resolves a hostname once, rejects any non-public address in the result set, and connects to the selected validated IP rather than resolving the hostname again.

## Security and contributing

Do not publish secrets, passwords, private IP inventories, or sensitive reports in issues. See [SECURITY.md](SECURITY.md) and [CONTRIBUTING.md](CONTRIBUTING.md). Add tests for behavior changes and document privacy implications for external integrations.

## License

MIT. See [LICENSE](LICENSE).
