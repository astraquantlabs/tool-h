from __future__ import annotations
import json
import sqlite3
import time
from pathlib import Path
from typing import Any

class HistoryStore:
    def __init__(self,path:Path):
        self.path=path; self.path.parent.mkdir(parents=True,exist_ok=True)
        with self._connect() as db: db.execute("CREATE TABLE IF NOT EXISTS assessments(id INTEGER PRIMARY KEY,kind TEXT NOT NULL,created_at REAL NOT NULL,summary_json TEXT NOT NULL)")
    def _connect(self)->sqlite3.Connection:
        db=sqlite3.connect(self.path); db.execute("PRAGMA journal_mode=WAL"); return db
    def record(self,kind:str,summary:dict[str,Any])->None:
        if not kind or len(kind)>64: raise ValueError("Invalid assessment kind.")
        payload=json.dumps(summary,sort_keys=True)
        with self._connect() as db: db.execute("INSERT INTO assessments(kind,created_at,summary_json) VALUES(?,?,?)",(kind,time.time(),payload))
    def recent(self,limit:int=20)->list[dict[str,Any]]:
        if not 1<=limit<=100: raise ValueError("Limit must be between 1 and 100.")
        with self._connect() as db: rows=db.execute("SELECT kind,created_at,summary_json FROM assessments ORDER BY id DESC LIMIT ?",(limit,)).fetchall()
        return [{"kind":r[0],"created_at":r[1],"summary":json.loads(r[2])} for r in rows]
