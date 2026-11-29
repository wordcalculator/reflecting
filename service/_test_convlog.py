"""Tests for service/convlog.py, the conversation log, on scratch files of its own.
Tampering is tried only on a copy of the test log, with its protections removed on purpose,
to prove that verify() finds what the database's own refusals would otherwise have stopped."""
import hashlib
import os
import shutil
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import convlog

LOG = os.path.expanduser("~/reflecting/tangle/_scratch_convlog_test.db")
COPY = LOG + ".tamper"
for path in (LOG, COPY):
    if os.path.exists(path):
        os.remove(path)

results = []


def check(name, condition):
    results.append(bool(condition))
    print(("PASS " if condition else "FAIL ") + name)


def refused_by_database(sql, path=LOG):
    """True when the database itself refuses the statement."""
    conn = sqlite3.connect(path)
    try:
        conn.execute(sql)
        conn.commit()
    except sqlite3.DatabaseError as e:
        return "append-only" in str(e)
    finally:
        conn.close()
    return False


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def tampered(sql):
    """A fresh copy of the log with its two refusals removed, the statement applied, and the copy verified."""
    shutil.copyfile(LOG, COPY)
    conn = sqlite3.connect(COPY)
    conn.execute("DROP TRIGGER turns_refuse_update")
    conn.execute("DROP TRIGGER turns_refuse_delete")
    conn.execute(sql)
    conn.commit()
    conn.close()
    return convlog.ConversationLog(COPY).verify()


log = convlog.ConversationLog(LOG)
check("C01 a new log is empty and intact", log.verify() == {"intact": True, "turns": 0, "breaks_at": None, "reason": None})

first = log.append(None, {"question": "What is a repulsor?", "care": "talk", "web": False, "answer": ["A repulsor ..."]})
check("C02 the first turn starts a conversation and follows the starting point",
      first["seq"] == 1 and first["conversation_id"].startswith("c"))
second = log.append(first["conversation_id"], {"question": "And an attractor?", "care": "careful", "web": False,
                                              "answer": ["An attractor ..."], "outcome": {"status": "certifiable"}})
conn = sqlite3.connect(LOG)
prev = conn.execute("SELECT prev_hash FROM turns WHERE seq = 2").fetchone()[0]
conn.close()
check("C03 each turn carries the hash of the turn before it", prev == first["hash"])

other = log.append(None, {"question": "Who won the 1998 World Cup?", "care": "talk", "web": True, "answer": ["..."]})
hist = log.history()
check("C04 history lists each conversation, most recently used first, with its first question and count",
      [h["conversation_id"] for h in hist] == [other["conversation_id"], first["conversation_id"]]
      and hist[1]["first_question"] == "What is a repulsor?" and hist[1]["questions"] == 2)

turns = log.read_conversation(first["conversation_id"])
check("C05 a conversation reads back in order, every field intact",
      [t["seq"] for t in turns] == [1, 2] and turns[1]["record"]["outcome"] == {"status": "certifiable"}
      and turns[1]["record"]["care"] == "careful")
check("C06 an unknown conversation reads as none", log.read_conversation("c-nope") is None)

gisted = log.append(first["conversation_id"], {"question": "Why?", "care": "talk", "web": False, "answer": ["..."],
                                               "gist": "Asked twice before."})
back = log.read_conversation(first["conversation_id"])[-1]["record"]
check("C07 a gist is kept only as commentary, never under its own name",
      back.get("gist_commentary") == "Asked twice before." and "gist" not in back)

fix = log.append(first["conversation_id"], {"corrects": second["turn_id"], "note": "the attractor answer was incomplete"},
                 kind="correction")
check("C08 a correction is a new turn; the turn it corrects is unchanged",
      fix["kind"] == "correction" and log.read_conversation(first["conversation_id"])[1]["hash"] == second["hash"])
try:
    log.append(first["conversation_id"], {"corrects": "t-nope"}, kind="correction")
    check("C09 a correction must point to a real earlier turn", False)
except ValueError:
    check("C09 a correction must point to a real earlier turn", True)
check("C10 corrections are not counted as questions", log.history()[0]["questions"] == 3)

check("C11 the log is intact after five turns; the refused correction wrote nothing", log.verify() == {"intact": True, "turns": 5, "breaks_at": None, "reason": None})
check("C12 the database refuses to change a turn", refused_by_database("UPDATE turns SET record = '{}' WHERE seq = 2"))
check("C13 the database refuses to remove a turn", refused_by_database("DELETE FROM turns WHERE seq = 2"))

v = tampered("UPDATE turns SET created_at = '2020-01-01T00:00:00' WHERE seq = 2")
check("C14 a changed time is found, not only changed text", not v["intact"] and v["breaks_at"] == 2)
v = tampered("UPDATE turns SET record = replace(record, 'careful', 'record') WHERE seq = 2")
check("C15 a changed care level is found", not v["intact"] and v["breaks_at"] == 2)
v = tampered("DELETE FROM turns WHERE seq = 3")
check("C16 a removed turn is found, and where", not v["intact"] and v["breaks_at"] == 4 and "missing" in v["reason"])
v = tampered("UPDATE turns SET conversation_id = 'c-moved' WHERE seq = 1")
check("C17 a turn moved to another conversation is found", not v["intact"] and v["breaks_at"] == 1)

before = md5_of(LOG)
log.verify()
log.history()
log.read_conversation(first["conversation_id"])
check("C18 verifying and reading write nothing", md5_of(LOG) == before)

window_a, window_b = convlog.ConversationLog(LOG), convlog.ConversationLog(LOG)
a1 = window_a.append(None, {"question": "window A", "care": "talk", "web": False, "answer": []})
b1 = window_b.append(None, {"question": "window B", "care": "talk", "web": False, "answer": []})
a2 = window_a.append(a1["conversation_id"], {"question": "window A again", "care": "talk", "web": False, "answer": []})
check("C19 two windows on one log keep one unbroken chain", log.verify()["intact"] and log.verify()["turns"] == 8
      and [h["first_question"] for h in log.history()][:2] == ["window A", "window B"])

os.remove(COPY)
print("\n%d of %d assertions passed" % (sum(results), len(results)))
