"""
reflecting_tangle.py — the record as a chain (decision 34, November 8, 2026; written as reflecting_tangle_v2.py).

Every node is written once. Its hash covers every fact field and the hash of the node before it, so a change to
any field, or a missing node, is found by verify_chain(). The database itself refuses UPDATE and DELETE.
Every change of state (supersede, label, hide, and later vouch) is a new node that points to the node it concerns;
status, lineage, labels and reference counts are worked out from the chain each time it is read.
Checking only reads. Purge means hide: the node leaves default reads but stays in the chain, with who, when and why.
Same function names as the first tangle, so callers keep working; the first tangle stays as a read-only archive.
"""

import hashlib
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone

DB_PATH = os.path.expanduser("~/reflecting/tangle/record.db")
GENESIS = "0" * 64
FACTS = ("seq", "node_id", "session_id", "parent_ids", "member", "action", "content", "payload", "domain",
         "created_at", "prev_hash")
# Actions that change another node's state. They are nodes like any other, in the same chain.
SUPERSEDE, LABEL, HIDE = "supersede", "label", "hide"
SCHEMA = """
CREATE TABLE IF NOT EXISTS nodes (
    seq INTEGER PRIMARY KEY,
    node_id TEXT UNIQUE NOT NULL,
    session_id TEXT,
    parent_ids TEXT NOT NULL,
    member TEXT,
    action TEXT NOT NULL,
    content TEXT,
    payload TEXT NOT NULL,
    domain TEXT,
    created_at TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    hash TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS nodes_domain_action ON nodes (domain, action);
CREATE TRIGGER IF NOT EXISTS nodes_refuse_update BEFORE UPDATE ON nodes
BEGIN SELECT RAISE(ABORT, 'the record is append-only: a node is never changed'); END;
CREATE TRIGGER IF NOT EXISTS nodes_refuse_delete BEFORE DELETE ON nodes
BEGIN SELECT RAISE(ABORT, 'the record is append-only: a node is never removed'); END;
"""


def init_db(path=None):
    """Opens the record for writing, creating the table, its index and its two refusals if they are missing."""
    conn = sqlite3.connect(path or DB_PATH, timeout=10)
    conn.executescript(SCHEMA)
    return conn


def _read(path=None):
    """A read-only connection, so a reader can never write. A record that does not exist yet reads as empty."""
    target = path or DB_PATH
    if not os.path.exists(target):
        return None
    conn = sqlite3.connect("file:%s?mode=ro" % target, uri=True, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def node_hash(facts):
    """The hash of one node: every fact field, as sorted JSON, so no two different nodes can share a text."""
    return hashlib.sha256(json.dumps({k: facts[k] for k in FACTS}, sort_keys=True,
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


def compute_hash(content, payload):
    """Kept for callers of the first tangle: the first tangle's content-and-payload hash, used to check imports."""
    payload_str = json.dumps(payload, sort_keys=True) if payload else ""
    return hashlib.sha256(((content or "") + payload_str).encode("utf-8")).hexdigest()


def write_node(session_id, member, action, content, payload=None, domain=None, parent_ids=None, node_id=None,
               path=None):
    """Appends one node to the chain and returns its node_id. Every parent must already be in the record.
    node_id is given only when importing, to keep a node's original id; otherwise a fresh one is made."""
    parents = list(parent_ids or [])
    conn = init_db(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        for pid in parents:
            if not conn.execute("SELECT 1 FROM nodes WHERE node_id = ?", (pid,)).fetchone():
                raise ValueError("parent %s is not in the record" % pid)
        last = conn.execute("SELECT seq, hash FROM nodes ORDER BY seq DESC LIMIT 1").fetchone()
        stamp = datetime.now(timezone.utc)
        facts = {"seq": (last[0] + 1) if last else 1,
                 "node_id": node_id or "%s_%s_%s" % (stamp.strftime("%Y%m%d_%H%M%S"), member, uuid.uuid4().hex[:12]),
                 "session_id": session_id, "parent_ids": json.dumps(parents), "member": member, "action": action,
                 "content": content, "payload": json.dumps(payload or {}, sort_keys=True, ensure_ascii=False),
                 "domain": domain, "created_at": stamp.isoformat(timespec="microseconds"),
                 "prev_hash": last[1] if last else GENESIS}
        if conn.execute("SELECT 1 FROM nodes WHERE node_id = ?", (facts["node_id"],)).fetchone():
            raise ValueError("node_id %s is already in the record" % facts["node_id"])
        conn.execute("INSERT INTO nodes (%s, hash) VALUES (%s)" % (", ".join(FACTS), ", ".join("?" * (len(FACTS) + 1))),
                     [facts[k] for k in FACTS] + [node_hash(facts)])
        conn.commit()
        return facts["node_id"]
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def verify_chain(path=None):
    """Reads the whole chain and reports whether it is intact, how many nodes it holds, and where it first breaks."""
    conn = _read(path)
    if conn is None:
        return {"intact": True, "nodes": 0, "breaks_at": None, "reason": None}
    try:
        prev, count = GENESIS, 0
        for row in conn.execute("SELECT * FROM nodes ORDER BY seq"):
            count += 1
            facts = dict(row)
            if facts["seq"] != count:
                return {"intact": False, "nodes": count, "breaks_at": facts["seq"],
                        "reason": "node %d is missing before node %d" % (count, facts["seq"])}
            if facts["prev_hash"] != prev:
                return {"intact": False, "nodes": count, "breaks_at": count, "reason": "the link to the node before is broken"}
            if node_hash(facts) != facts["hash"]:
                return {"intact": False, "nodes": count, "breaks_at": count, "reason": "a field of this node has changed"}
            prev = facts["hash"]
        return {"intact": True, "nodes": count, "breaks_at": None, "reason": None}
    finally:
        conn.close()


def verify_node(node_id, path=None):
    """True when the node's own hash holds and it links to the node before it; False when not; None when unknown.
    Reads only: a failed check is reported, never written."""
    conn = _read(path)
    if conn is None:
        return None
    try:
        row = conn.execute("SELECT * FROM nodes WHERE node_id = ?", (node_id,)).fetchone()
        if row is None:
            return None
        facts = dict(row)
        before = conn.execute("SELECT hash FROM nodes WHERE seq = ?", (facts["seq"] - 1,)).fetchone()
        expected_prev = before[0] if before else (GENESIS if facts["seq"] == 1 else None)
        return node_hash(facts) == facts["hash"] and facts["prev_hash"] == expected_prev
    finally:
        conn.close()


def audit_integrity(path=None):
    """Checks every node and the chain as a whole. Reads only."""
    conn = _read(path)
    ids = [r[0] for r in conn.execute("SELECT node_id FROM nodes ORDER BY seq")] if conn else []
    if conn:
        conn.close()
    good = sum(1 for i in ids if verify_node(i, path))
    return {"verified": good, "tamper_detected": len(ids) - good, "chain": verify_chain(path)}


def _all(path=None):
    conn = _read(path)
    if conn is None:
        return []
    try:
        out = []
        for row in conn.execute("SELECT * FROM nodes ORDER BY seq"):
            d = dict(row)
            d["parent_ids"] = json.loads(d["parent_ids"])
            d["payload"] = json.loads(d["payload"])
            out.append(d)
        return out
    finally:
        conn.close()


def _state(everything):
    """What the state-changing nodes say about each node: who supersedes it, its labels, and whether it is hidden."""
    superseded, labels, hidden = {}, {}, {}
    for n in everything:
        p = n["payload"]
        if n["action"] == SUPERSEDE:
            superseded[p["superseded"]] = p["by"]
        elif n["action"] == LABEL:
            labels.setdefault(p["node_id"], []).append({"label": p["label"], "reason": p["reason"], "by": n["member"],
                                                        "at": n["created_at"]})
        elif n["action"] == HIDE:
            hidden[p["node_id"]] = {"reason": p["reason"], "by": n["member"], "at": n["created_at"]}
    return superseded, labels, hidden


def _with_state(n, superseded, labels, hidden, everything):
    n = dict(n)
    n["superseded_by"] = superseded.get(n["node_id"])
    n["labels"] = [l["label"] for l in labels.get(n["node_id"], [])]
    n["hidden"] = n["node_id"] in hidden
    n["status"] = "hidden" if n["hidden"] else ("superseded" if n["superseded_by"] else "active")
    n["reference_count"] = sum(1 for m in everything if n["node_id"] in m["parent_ids"])
    return n


def nodes(domain=None, action=None, session_id=None, include_hidden=False, path=None):
    """Nodes in chain order, each with its state worked out from the chain. Hidden nodes are left out by default."""
    everything = _all(path)
    superseded, labels, hidden = _state(everything)
    out = []
    for n in everything:
        if (domain is None or n["domain"] == domain) and (action is None or n["action"] == action) \
                and (session_id is None or n["session_id"] == session_id) and (include_hidden or n["node_id"] not in hidden):
            out.append(_with_state(n, superseded, labels, hidden, everything))
    return out


def get_node(node_id, path=None):
    """One node with its state, hidden or not; None when it is not in the record."""
    found = [n for n in nodes(include_hidden=True, path=path) if n["node_id"] == node_id]
    return found[0] if found else None


def get_session_nodes(session_id, path=None):
    return nodes(session_id=session_id, path=path)


def _event(action, target, payload, by, reason, parents, path):
    if get_node(target, path) is None:
        raise ValueError("node %s is not in the record" % target)
    if not reason:
        raise ValueError("a %s needs a reason" % action)
    return write_node(session_id="%s_%s" % (action, target), member=by, action=action, content="%s %s: %s"
                      % (action, target, reason), payload=payload, domain="governance", parent_ids=parents, path=path)


def supersede_node(old_node_id, new_node_id, by, reason, path=None):
    """Records that new_node_id replaces old_node_id. Both stay in the record. Refused when the old node is already
    superseded, when either is missing, or when the replacement would make the lineage loop."""
    old, new = get_node(old_node_id, path), get_node(new_node_id, path)
    if old is None or new is None:
        raise ValueError("both nodes must be in the record")
    if old["superseded_by"]:
        raise ValueError("%s is already superseded by %s" % (old_node_id, old["superseded_by"]))
    if old_node_id in current_version(new_node_id, path)["lineage"]:
        raise ValueError("superseding %s by %s would make the lineage loop" % (old_node_id, new_node_id))
    return _event(SUPERSEDE, old_node_id, {"superseded": old_node_id, "by": new_node_id, "reason": reason}, by, reason,
                  [old_node_id, new_node_id], path)


def label_node(node_id, label, reason, by, path=None):
    """Adds a label to a node, such as test; the node stays visible and unchanged."""
    return _event(LABEL, node_id, {"node_id": node_id, "label": label, "reason": reason}, by, reason, [node_id], path)


def hide_node(node_id, reason, by, path=None):
    """Hides a node from default reads. It stays in the chain, with who hid it, when and why."""
    return _event(HIDE, node_id, {"node_id": node_id, "reason": reason}, by, reason, [node_id], path)


def purge_node(node_id, reason, purged_by="Human", path=None):
    """Purge means hide (decision 34)."""
    if get_node(node_id, path) is None:
        return {"error": "node_id %s not found" % node_id}
    return {"status": "hidden", "node_id": node_id, "purge_record_id": hide_node(node_id, reason, purged_by, path)}


def superseded_by(node_id, path=None):
    n = get_node(node_id, path)
    return n["superseded_by"] if n else None


def predecessors(node_id, path=None):
    """The node or nodes that node_id replaced."""
    return [n["payload"]["superseded"] for n in nodes(action=SUPERSEDE, include_hidden=True, path=path)
            if n["payload"]["by"] == node_id]


def current_version(node_id, path=None):
    """Follows supersessions forward to the current version, with the whole lineage."""
    everything = _all(path)
    if not any(n["node_id"] == node_id for n in everything):
        return {"error": "node_id %s not found" % node_id, "lineage": []}
    superseded = _state(everything)[0]
    lineage = [node_id]
    while lineage[-1] in superseded:
        nxt = superseded[lineage[-1]]
        if nxt in lineage:
            return {"error": "cycle in supersession lineage", "lineage": lineage + [nxt]}
        lineage.append(nxt)
    return {"current_node_id": lineage[-1], "is_current": len(lineage) == 1, "lineage": lineage}
