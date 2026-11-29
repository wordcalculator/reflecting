"""Tests for tangle/reflecting_tangle.py, the record as a chain (decision 34), on scratch files of its own.
Tampering is tried only on a copy, with its two refusals removed on purpose, to prove verify_chain() finds what
the database's own refusals would otherwise have stopped. The live record is never opened."""
import hashlib
import os
import shutil
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reflecting_tangle as rt

REC = os.path.expanduser("~/reflecting/tangle/_scratch_chain_test.db")
COPY = REC + ".tamper"
for p in (REC, COPY):
    if os.path.exists(p):
        os.remove(p)
results = []


def check(name, condition):
    results.append(bool(condition))
    print(("PASS " if condition else "FAIL ") + name)


def refused(fn):
    """True when the call is refused, by the module or by the database itself."""
    try:
        fn()
    except (ValueError, sqlite3.DatabaseError):
        return True
    return False


def run_sql(sql, path=REC):
    conn = sqlite3.connect(path)
    try:
        conn.execute(sql)
        conn.commit()
    finally:
        conn.close()


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def tampered(sql):
    """A copy with its refusals removed, the statement applied, and the copy's chain checked."""
    shutil.copyfile(REC, COPY)
    conn = sqlite3.connect(COPY)
    conn.execute("DROP TRIGGER nodes_refuse_update")
    conn.execute("DROP TRIGGER nodes_refuse_delete")
    conn.execute(sql)
    conn.commit()
    conn.close()
    return rt.verify_chain(COPY)


check("T01 a record that does not exist yet reads as empty and intact",
      rt.verify_chain(REC) == {"intact": True, "nodes": 0, "breaks_at": None, "reason": None} and rt.nodes(path=REC) == [])
a = rt.write_node("s1", "Human", "certified_entry", "Copper melts at 1085 C.", {"topic": "copper"}, "corpus", path=REC)
b = rt.write_node("s1", "System", "constraint_prediction", "a prediction", {"score": 0.4}, "verifier_ledger",
                  parent_ids=[a], path=REC)
conn = sqlite3.connect(REC)
row1, row2 = conn.execute("SELECT seq, prev_hash, hash FROM nodes ORDER BY seq").fetchall()
conn.close()
check("T02 the first node follows the starting point; each node carries the hash of the one before",
      row1[0] == 1 and row1[1] == rt.GENESIS and row2[1] == row1[2])
check("T03 a parent must already be in the record",
      refused(lambda: rt.write_node("s", "x", "y", "z", parent_ids=["nope"], path=REC)))
old = rt.write_node("s2", "Human", "certified_entry", "an older entry", node_id="20260915_old_1", path=REC)
check("T04 an imported node keeps its own id, and an id is never used twice",
      old == "20260915_old_1" and refused(lambda: rt.write_node("s", "Human", "x", "again", node_id=old, path=REC)))
check("T05 writing a node changes no other node; references are counted when read",
      rt.get_node(a, REC)["reference_count"] == 1 and rt.verify_chain(REC)["intact"])
check("T06 the database refuses to change a node", refused(lambda: run_sql("UPDATE nodes SET content = 'x' WHERE seq = 1")))
check("T07 the database refuses to remove a node", refused(lambda: run_sql("DELETE FROM nodes WHERE seq = 1")))

new = rt.write_node("s1", "Human", "certified_entry", "Copper melts at 1084.62 C.", {"topic": "copper"}, "corpus", path=REC)
sup = rt.supersede_node(a, new, "Matty", "a more precise figure", path=REC)
check("T08 a supersession is a new node; both entries stay, and the lineage is read from the chain",
      rt.superseded_by(a, REC) == new and rt.predecessors(new, REC) == [a]
      and rt.current_version(a, REC) == {"current_node_id": new, "is_current": False, "lineage": [a, new]}
      and rt.get_node(a, REC)["status"] == "superseded" and rt.get_node(a, REC)["content"] == "Copper melts at 1085 C.")
check("T09 a node is superseded once; a loop and an unknown node are refused",
      refused(lambda: rt.supersede_node(a, old, "Matty", "again", path=REC))
      and refused(lambda: rt.supersede_node(new, a, "Matty", "loop", path=REC))
      and refused(lambda: rt.supersede_node("nope", new, "Matty", "unknown", path=REC)))
check("T10 every change of state needs a reason", refused(lambda: rt.label_node(old, "test", "", "Matty", path=REC)))
rt.label_node(old, "test", "written to test supersession", "Matty", path=REC)
check("T11 a labelled node stays visible and unchanged, carrying its label",
      rt.get_node(old, REC)["labels"] == ["test"] and old in [n["node_id"] for n in rt.nodes(path=REC)]
      and rt.get_node(old, REC)["content"] == "an older entry")
hid = rt.purge_node(b, "a prediction made in error", "Matty", path=REC)
check("T12 purge means hide: gone from default reads, kept in the chain with who, when and why",
      hid["status"] == "hidden" and b not in [n["node_id"] for n in rt.nodes(path=REC)]
      and rt.get_node(b, REC)["hidden"] and b in [n["node_id"] for n in rt.nodes(include_hidden=True, path=REC)]
      and rt.purge_node("nope", "x", path=REC).get("error"))
check("T13 reads by domain and action replace the old direct SQL",
      [n["node_id"] for n in rt.nodes(domain="corpus", action="certified_entry", path=REC)] == [a, new]
      and rt.nodes(domain="governance", action="supersede", path=REC)[0]["payload"]["by"] == new)
total = rt.verify_chain(REC)["nodes"]
check("T14 the record is intact after every kind of node", rt.verify_chain(REC)["intact"] and total == 7
      and rt.audit_integrity(REC)["verified"] == total)

v = tampered("UPDATE nodes SET member = 'Someone' WHERE seq = 1")
check("T15 a changed author is found, not only changed text", not v["intact"] and v["breaks_at"] == 1)
v = tampered("UPDATE nodes SET created_at = '2020-01-01' WHERE seq = 2")
check("T16 a changed time is found", not v["intact"] and v["breaks_at"] == 2)
v = tampered("UPDATE nodes SET parent_ids = '[]' WHERE seq = 2")
check("T17 a changed parent is found", not v["intact"] and v["breaks_at"] == 2)
v = tampered("DELETE FROM nodes WHERE seq = 3")
check("T18 a removed node is found, and where", not v["intact"] and v["breaks_at"] == 4 and "missing" in v["reason"])
v = tampered("UPDATE nodes SET content = 'Copper melts at 2000 C.', hash = '%s' WHERE seq = 1" % ("f" * 64))
check("T19 a changed node given a forged hash is still found",
      not v["intact"] and v["breaks_at"] == 1)
check("T20 verify_node finds a changed node in the copy without writing to it",
      rt.verify_node(a, COPY) is False and rt.verify_node(new, REC) is True and rt.verify_node("nope", REC) is None)

before = md5_of(REC)
rt.verify_chain(REC), rt.audit_integrity(REC), rt.nodes(path=REC), rt.verify_node(a, REC), rt.current_version(a, REC)
check("T21 checking and reading write nothing", md5_of(REC) == before)
check("T22 the first tangle's content hash is still available for checking imports",
      rt.compute_hash("x", {"b": 1, "a": 2}) == rt.compute_hash("x", {"a": 2, "b": 1}))

os.remove(COPY)
print("\n%d of %d assertions passed" % (sum(results), len(results)))
