import json
import pytest
from tool_h.reporting import export_json
from tool_h.storage import HistoryStore

def test_history_round_trip(tmp_path)->None:
    store=HistoryStore(tmp_path/"history.sqlite3"); store.record("system_check",{"status":"ok"})
    assert store.recent(1)[0]["summary"]=={"status":"ok"}

def test_history_limit_is_bounded(tmp_path)->None:
    with pytest.raises(ValueError): HistoryStore(tmp_path/"history.sqlite3").recent(101)

def test_report_export(tmp_path)->None:
    path=export_json("unit_test",{"status":"ok"},tmp_path)
    assert json.loads(path.read_text())["result"]["status"]=="ok"
