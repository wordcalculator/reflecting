"""Reflecting conversation log: every turn of every conversation, kept apart from the certified record.
The log is append-only and provable. Each turn's hash covers every field of the turn together with the hash
of the turn before it, so a changed, removed or reordered turn breaks the chain at that point and verify()
names where. The database itself refuses UPDATE and DELETE on turns. A correction is a new turn that points
to the one it corrects. A gist, when kept, is stored only as commentary (decision 29)."""
import hashlib
import json
import os
import sqlite3
import time
import uuid

GENESIS = "0" * 64
KINDS = ("turn", "correction")

SCHEMA = """
CREATE TABLE IF NOT EXISTS turns (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    turn_id TEXT UNIQUE NOT NULL,
    conversation_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    created_at TEXT NOT NULL,
    record TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    hash TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS turns_by_conversation ON turns (conversation_id, seq);
CREATE TRIGGER IF NOT EXISTS turns_refuse_update BEFORE UPDATE ON turns
BEGIN SELECT RAISE(ABORT, 'the conversation log is append-only: turns cannot be changed'); END;
CREATE TRIGGER IF NOT EXISTS turns_refuse_delete BEFORE DELETE ON turns
BEGIN SELECT RAISE(ABORT, 'the conversation log is append-only: turns cannot be removed'); END;
"""


def canonical(value):
    """One fixed text for any record: keys sorted, no spaces, so the same turn always hashes the same."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def turn_hash(seq, turn_id, conversation_id, kind, created_at, record_text, prev_hash):
    """The hash of a whole turn: every field, in a fixed order, joined to the previous turn's hash."""
    body = canonical([seq, turn_id, conversation_id, kind, created_at, record_text, prev_hash])
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


class ConversationLog:
    def __init__(self, path):
        self.path = path
        conn = sqlite3.connect(path)
        try:
            conn.executescript(SCHEMA)
            conn.commit()
        finally:
            conn.close()

    def _read_only(self):
        # Reading and verifying open the file read-only, so they can never write to the log.
        return sqlite3.connect("file:%s?mode=ro" % os.path.abspath(self.path), uri=True)

    def append(self, conversation_id, record, kind="turn"):
        """Adds one turn and returns it. With no conversation_id, the turn starts a new conversation.
        A correction must name, in record["corrects"], an earlier turn of the same conversation."""
        if kind not in KINDS:
            raise ValueError("kind must be one of %s" % (KINDS,))
        record = dict(record)
        if "gist" in record:
            # Decision 29: the gist is kept only as commentary, under its own name, never as a fact.
            record["gist_commentary"] = record.pop("gist")
        conversation_id = conversation_id or "c" + uuid.uuid4().hex[:12]
        turn_id = "t" + uuid.uuid4().hex[:12]
        created_at = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())
        record_text = canonical(record)
        conn = sqlite3.connect(self.path, isolation_level=None)
        try:
            # Taking the write lock first means two windows appending at once still form one unbroken chain.
            conn.execute("BEGIN IMMEDIATE")
            if kind == "correction":
                target = conn.execute("SELECT 1 FROM turns WHERE turn_id = ? AND conversation_id = ?",
                                      (record.get("corrects"), conversation_id)).fetchone()
                if not target:
                    raise ValueError("a correction must point to an earlier turn of the same conversation")
            last = conn.execute("SELECT seq, hash FROM turns ORDER BY seq DESC LIMIT 1").fetchone()
            seq = (last[0] + 1) if last else 1
            prev_hash = last[1] if last else GENESIS
            digest = turn_hash(seq, turn_id, conversation_id, kind, created_at, record_text, prev_hash)
            conn.execute("INSERT INTO turns (seq, turn_id, conversation_id, kind, created_at, record, prev_hash, hash) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         (seq, turn_id, conversation_id, kind, created_at, record_text, prev_hash, digest))
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()
        return {"seq": seq, "turn_id": turn_id, "conversation_id": conversation_id, "kind": kind,
                "created_at": created_at, "record": record, "hash": digest}

    def verify(self):
        """Walks the whole chain and recomputes every hash. Reads only. Returns whether the log is intact,
        how many turns it holds, and, when it is not intact, the first turn where the chain breaks and why."""
        conn = self._read_only()
        try:
            rows = conn.execute("SELECT seq, turn_id, conversation_id, kind, created_at, record, prev_hash, hash "
                                "FROM turns ORDER BY seq").fetchall()
        finally:
            conn.close()
        expected_prev, expected_seq = GENESIS, 1
        for seq, turn_id, conversation_id, kind, created_at, record_text, prev_hash, digest in rows:
            if seq != expected_seq:
                return {"intact": False, "turns": len(rows), "breaks_at": seq,
                        "reason": "turn %d is missing" % expected_seq}
            if prev_hash != expected_prev:
                return {"intact": False, "turns": len(rows), "breaks_at": seq,
                        "reason": "turn %d does not follow the turn before it" % seq}
            if turn_hash(seq, turn_id, conversation_id, kind, created_at, record_text, prev_hash) != digest:
                return {"intact": False, "turns": len(rows), "breaks_at": seq,
                        "reason": "turn %d was changed after it was written" % seq}
            expected_prev, expected_seq = digest, seq + 1
        return {"intact": True, "turns": len(rows), "breaks_at": None, "reason": None}

    def history(self):
        """Every conversation, newest first: its id, when it started, its first question and how many questions."""
        conn = self._read_only()
        try:
            rows = conn.execute("SELECT conversation_id, MIN(seq), MAX(seq), COUNT(*) FROM turns "
                                "WHERE kind = 'turn' GROUP BY conversation_id ORDER BY MAX(seq) DESC").fetchall()
            out = []
            for conversation_id, first_seq, _, questions in rows:
                created_at, record_text = conn.execute("SELECT created_at, record FROM turns WHERE seq = ?",
                                                       (first_seq,)).fetchone()
                out.append({"conversation_id": conversation_id, "started": created_at,
                            "first_question": json.loads(record_text).get("question"), "questions": questions})
            return out
        finally:
            conn.close()

    def read_conversation(self, conversation_id):
        """Every turn of one conversation, in order, or None when no such conversation exists."""
        conn = self._read_only()
        try:
            rows = conn.execute("SELECT seq, turn_id, kind, created_at, record, hash FROM turns "
                                "WHERE conversation_id = ? ORDER BY seq", (conversation_id,)).fetchall()
        finally:
            conn.close()
        if not rows:
            return None
        return [{"seq": seq, "turn_id": turn_id, "conversation_id": conversation_id, "kind": kind,
                 "created_at": created_at, "record": json.loads(record_text), "hash": digest}
                for seq, turn_id, kind, created_at, record_text, digest in rows]
