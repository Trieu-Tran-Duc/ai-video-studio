"""Local SQLite FTS5 smoke; does not establish Windows driver support."""
import sqlite3, json, platform, unicodedata, time
from pathlib import Path
start=time.monotonic()
db=sqlite3.connect(":memory:")
try:
    db.execute("CREATE VIRTUAL TABLE corpus USING fts5(channel UNINDEXED, text, tokenize='unicode61 remove_diacritics 0')")
    rows=[("a","Hình học trực quan"),("a","Chuyển động chữ"),("b","Hình học riêng")]
    db.executemany("INSERT INTO corpus VALUES(?,?)",[(c,unicodedata.normalize("NFC",v)) for c,v in rows])
    query=lambda c: db.execute("SELECT text FROM corpus WHERE corpus MATCH ? AND channel=? ORDER BY bm25(corpus),rowid",('"hình học"',c)).fetchall()
    found=query("a")
    assert found==[("Hình học trực quan",)]
    db.execute("DELETE FROM corpus WHERE channel=?",("a",))
    assert not query("a") and query("b")==[("Hình học riêng",)]
    result={"status":"pass","scope":"synthetic local lexical search & deletion only","sqliteVersion":sqlite3.sqlite_version,"os":platform.platform(),"rows":3,"isolation":True,"delete":True,"elapsedMs":round((time.monotonic()-start)*1000,3),"limitations":"Python SQLite build only; not pinned Windows Electron driver, semantic originality or performance benchmark"}
except Exception as e:
    result={"status":"unavailable-or-fail","sqliteVersion":sqlite3.sqlite_version,"detail":type(e).__name__+": "+str(e)}
finally:
    db.close()
p=Path(__file__).resolve().parents[1]/"evidence/fts-smoke.json";p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(result)
