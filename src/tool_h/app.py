from __future__ import annotations
import json
from typing import Any
from rich.text import Text
from textual import on
from textual.app import App,ComposeResult
from textual.containers import Horizontal,Vertical
from textual.widgets import Button,Footer,Header,Input,RichLog,Static
from tool_h.config import data_dir,database_path
from tool_h.reporting import export_json
from tool_h.services.dns import resolve_hostname
from tool_h.services.password import assess_password
from tool_h.services.system import network_interfaces,system_snapshot
from tool_h.services.tls import inspect_certificate
from tool_h.services.web import inspect_headers
from tool_h.storage import HistoryStore

class ToolHApp(App[None]):
    TITLE="TOOL-H // ASTRAQUANT LABS"; SUB_TITLE="DEFENSIVE SECURITY CONSOLE"
    CSS="""Screen {background:#070b10;color:#d8e5ee;} #brand {height:3;content-align:center middle;color:#55f2b2;text-style:bold;border:round #1b8f70;} #status {height:3;color:#5edfff;content-align:center middle;} #layout {height:1fr;} #menu {width:34;border:round #176c62;padding:1;} #workspace {width:1fr;border:round #176c62;padding:1;} #output {height:1fr;border:round #284b5a;} Button {width:100%;margin-bottom:1;background:#10251f;border:round #237d62;} Button:hover {background:#174b3a;} Input {margin:1 0;border:round #287b88;} .section-title {color:#55f2b2;text-style:bold;}"""
    BINDINGS = (("q", "quit", "Quit"), ("r", "refresh", "Refresh system"))
    def __init__(self)->None:
        super().__init__(); self.history=HistoryStore(database_path()); self.last_result:dict[str,Any]={}
    def compose(self)->ComposeResult:
        yield Header(); yield Static(" ▄▄▄  TOOL-H // SECURITY OPERATIONS TERMINAL  ▄▄▄ ",id="brand"); yield Static("LOCAL-FIRST • READ-ONLY DEFAULTS • AUTHORIZED ASSESSMENTS ONLY",id="status")
        with Horizontal(id="layout"):
            with Vertical(id="menu"):
                yield Static("MODULES",classes="section-title")
                for label,ident in [("01 System intelligence","system"),("02 Local interfaces","interfaces"),("03 Password analysis","password"),("04 DNS resolution","dns"),("05 TLS certificate","tls"),("06 Web security headers","web"),("07 Assessment history","history"),("08 Export last report","export"),("09 Clear output","clear")]: yield Button(label,id=ident)
            with Vertical(id="workspace"):
                yield Static("OPERATOR WORKSPACE",classes="section-title"); yield Input(placeholder="Hostname / URL / password (not saved)",id="target"); yield RichLog(id="output",wrap=True,markup=False,highlight=False)
        yield Footer()
    def on_mount(self)->None:
        log=self.query_one("#output",RichLog); log.write(Text("TOOL-H initialized.",style="bold green")); log.write(Text("Select a module. Network checks require a public target.",style="cyan")); self._system()
    def _write(self,title:str,payload:Any)->None:
        log=self.query_one("#output",RichLog); log.write(Text(f"\\n◆ {title}",style="bold #55f2b2")); log.write(json.dumps(payload,indent=2,default=str))
        if isinstance(payload,dict): self.last_result={"title":title,"data":payload}; self.history.record(title.lower().replace(" ","_"),payload)
    def _system(self)->None: self._write("SYSTEM INTELLIGENCE",system_snapshot())
    @on(Button.Pressed)
    def handle_button(self,event:Button.Pressed)->None:
        action=event.button.id; target=self.query_one("#target",Input).value.strip()
        try:
            if action=="system": self._system()
            elif action=="interfaces": self._write("LOCAL INTERFACES (NO HOST PROBING)",{"interfaces":network_interfaces()})
            elif action=="password":
                if not target: self.notify("Enter a password. It is processed locally and not saved.",severity="warning"); return
                result=assess_password(target); self._write("PASSWORD QUALITY (VALUE NOT STORED)",{"score_0_to_4":result.score,"entropy_bits_estimate":result.entropy_bits,"length":result.length,"findings":result.findings}); self.query_one("#target",Input).value=""
            elif action=="dns": self._write("DNS RESOLUTION",{"addresses":resolve_hostname(target)})
            elif action=="tls": self._write("TLS CERTIFICATE",inspect_certificate(target))
            elif action=="web": self._write("WEB SECURITY HEADERS",inspect_headers(target))
            elif action=="history": self._write("RECENT HISTORY",{"items":self.history.recent()})
            elif action=="export":
                if not self.last_result: self.notify("Run an assessment before exporting.",severity="warning"); return
                self.notify(f"Report exported: {export_json('assessment',self.last_result,data_dir()/'reports')}")
            elif action=="clear": self.query_one("#output",RichLog).clear()
        except (ValueError,OSError,RuntimeError) as exc:
            self.query_one("#output",RichLog).write(Text(f"Assessment error: {exc}",style="bold red")); self.notify(str(exc),severity="error")
    def action_refresh(self)->None: self._system()

def main()->None: ToolHApp().run()
if __name__=="__main__": main()
