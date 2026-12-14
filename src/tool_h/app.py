from __future__ import annotations

import asyncio
import json
from typing import Any

from rich.text import Text
from textual import on
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, RichLog, Static

from tool_h.config import data_dir, database_path
from tool_h.reporting import export_json
from tool_h.services.dependencies import run_dependency_audit
from tool_h.services.dns import resolve_hostname
from tool_h.services.local_audit import list_listening_services
from tool_h.services.password import assess_password
from tool_h.services.system import network_interfaces, system_snapshot
from tool_h.services.testing import run_self_tests
from tool_h.services.tls import inspect_certificate
from tool_h.services.web import inspect_headers
from tool_h.storage import HistoryStore


class ToolHApp(App[None]):
    TITLE = "TOOL-H // ASTRAQUANT LABS"
    SUB_TITLE = "DEFENSIVE SECURITY CONSOLE"
    CSS = """
    Screen {background:#070b10;color:#d8e5ee;}
    #brand {height:3;content-align:center middle;color:#55f2b2;text-style:bold;border:round #1b8f70;}
    #status {height:3;color:#5edfff;content-align:center middle;}
    #layout {height:1fr;}
    #menu {width:36;border:round #176c62;padding:1;overflow-y:auto;}
    #workspace {width:1fr;border:round #176c62;padding:1;}
    #output {height:1fr;border:round #284b5a;}
    Button {width:100%;margin-bottom:1;background:#10251f;border:round #237d62;}
    Button:hover {background:#174b3a;}
    Input {margin:1 0;border:round #287b88;}
    .section-title {color:#55f2b2;text-style:bold;}
    """

    BINDINGS = (("q", "quit", "Quit"), ("r", "refresh", "Refresh system"))

    def __init__(self) -> None:
        super().__init__()
        self.history = HistoryStore(database_path())
        self.last_result: dict[str, Any] = {}

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(" ▄▄▄  TOOL-H // SECURITY OPERATIONS TERMINAL  ▄▄▄ ", id="brand")
        yield Static(
            "LOCAL-FIRST • READ-ONLY DEFAULTS • AUTHORIZED ASSESSMENTS ONLY",
            id="status",
        )
        with Horizontal(id="layout"):
            with Vertical(id="menu"):
                yield Static("MODULES", classes="section-title")
                modules = [
                    ("01 System intelligence", "system"),
                    ("02 Local interfaces", "interfaces"),
                    ("03 Local listening services", "listeners"),
                    ("04 Password analysis", "password"),
                    ("05 DNS resolution", "dns"),
                    ("06 TLS certificate", "tls"),
                    ("07 Web security headers", "web"),
                    ("08 Dependency vulnerability audit", "dependencies"),
                    ("09 Run TOOL-H self-tests", "selftests"),
                    ("10 Assessment history", "history"),
                    ("11 Export last report", "export"),
                    ("12 Clear output", "clear"),
                ]
                for label, ident in modules:
                    yield Button(label, id=ident)
            with Vertical(id="workspace"):
                yield Static("OPERATOR WORKSPACE", classes="section-title")
                yield Input(
                    placeholder="Hostname or HTTPS/HTTP URL",
                    id="target",
                )
                yield Input(
                    placeholder="Password to assess (masked; local only)",
                    password=True,
                    id="password",
                )
                yield RichLog(id="output", wrap=True, markup=False, highlight=False)
        yield Footer()

    def on_mount(self) -> None:
        log = self.query_one("#output", RichLog)
        log.write(Text("TOOL-H initialized.", style="bold green"))
        log.write(Text("No remote host discovery or exploitation is performed.", style="cyan"))
        self._system()

    def _write(self, title: str, payload: Any) -> None:
        log = self.query_one("#output", RichLog)
        log.write(Text(f"\n◆ {title}", style="bold #55f2b2"))
        log.write(json.dumps(payload, indent=2, default=str))
        if isinstance(payload, dict):
            self.last_result = {"title": title, "data": payload}
            self.history.record(title.lower().replace(" ", "_"), payload)

    def _system(self) -> None:
        self._write("SYSTEM INTELLIGENCE", system_snapshot())

    @on(Button.Pressed)
    async def handle_button(self, event: Button.Pressed) -> None:
        action = event.button.id
        target = self.query_one("#target", Input).value.strip()
        password_input = self.query_one("#password", Input)
        try:
            if action == "system":
                self._system()
            elif action == "interfaces":
                self._write(
                    "LOCAL INTERFACES (PASSIVE INVENTORY)",
                    {"interfaces": network_interfaces()},
                )
            elif action == "listeners":
                self._write(
                    "LOCAL LISTENING SERVICES (NO REMOTE PROBING)",
                    list_listening_services(),
                )
            elif action == "password":
                password = password_input.value
                if not password:
                    self.notify("Enter a password in the masked field.", severity="warning")
                    return
                result = assess_password(password)
                self._write(
                    "PASSWORD QUALITY (VALUE NOT STORED)",
                    {
                        "score_0_to_4": result.score,
                        "entropy_bits_estimate": result.entropy_bits,
                        "length": result.length,
                        "findings": result.findings,
                    },
                )
                password_input.value = ""
            elif action == "dns":
                self._write("DNS RESOLUTION", {"addresses": resolve_hostname(target)})
            elif action == "tls":
                self._write("TLS CERTIFICATE", inspect_certificate(target))
            elif action == "web":
                self._write("WEB SECURITY HEADERS", inspect_headers(target))
            elif action == "dependencies":
                self.notify("Auditing installed packages; this contacts vulnerability databases.")
                result = await asyncio.to_thread(run_dependency_audit)
                self._write("DEPENDENCY VULNERABILITY AUDIT", result)
            elif action == "selftests":
                self.notify("Running TOOL-H's local test suite.")
                result = await asyncio.to_thread(run_self_tests)
                self._write("TOOL-H SELF-TEST RESULTS", result)
            elif action == "history":
                self._write("RECENT HISTORY", {"items": self.history.recent()})
            elif action == "export":
                if not self.last_result:
                    self.notify("Run an assessment before exporting.", severity="warning")
                    return
                path = export_json("assessment", self.last_result, data_dir() / "reports")
                self.notify(f"Report exported: {path}")
            elif action == "clear":
                self.query_one("#output", RichLog).clear()
        except (ValueError, OSError, RuntimeError) as exc:
            self.query_one("#output", RichLog).write(
                Text(f"Assessment error: {exc}", style="bold red")
            )
            self.notify(str(exc), severity="error")

    def action_refresh(self) -> None:
        self._system()


def main() -> None:
    ToolHApp().run()


if __name__ == "__main__":
    main()
