import contextlib
import hashlib
import io
import os
import sqlite3
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
import reflecting_base as rb
import reflecting_tangle as rt

LIVE_DB = os.path.expanduser("~/reflecting/tangle/record.db")
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_gate2.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(LIVE_DB)
if os.path.exists(SCRATCH):
    os.remove(SCRATCH)
rt.DB_PATH = SCRATCH
rt.init_db()

rb.log_constraint_prediction = lambda *a, **k: "stub_prediction"
rb.record_constraint_outcome = lambda *a, **k: None

MATERIAL = [
    {"text": "The Moon orbits the Earth once every 27.3 days. It has no atmosphere to speak of."},
    {"text": "Water boils at 100 degrees Celsius at sea level."},
]
WATER = "Water boils at 100 degrees Celsius at sea level."
MOON = "The Moon orbits the Earth once every 27.3 days."
GOOD = [{"sentence": WATER, "quote": WATER}, {"sentence": MOON, "quote": MOON}]
BAD = [{"sentence": "Water boils at 90 degrees Celsius at sea level.", "quote": WATER}]

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def rows():
    conn = sqlite3.connect(SCRATCH)
    n = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    conn.close()
    return n


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = fn(*a, **k)
    return out, buf.getvalue()


def never_called(prompt):
    raise AssertionError("prompt must not be shown for a refusal")


# S1 certify a good candidate
n0 = rows()
v = rb.verify_candidate("t", GOOD, "retrieved", MATERIAL)
r = rb.certify_content("t", None, verdict=v)
check("S1 good verdict -> certified, one node written", r["status"] == "certified" and rows() == n0 + 1)
check("S1 verify_node true", rt.verify_node(r["node_id"]) in (True, {"valid": True}) or bool(rt.verify_node(r["node_id"])))

conn = sqlite3.connect(SCRATCH)
cur = conn.execute("SELECT * FROM nodes WHERE node_id = ?", (r["node_id"],))
row = cur.fetchone()
cols = [d[0] for d in cur.description]
conn.close()
joined = "\n\n".join([WATER, MOON])
check("S1 stored text is the verdict's sentences", any(joined in str(c) for c in row))
check("S1 verdict stored on the node", any('"checks_not_run"' in str(c) for c in row))
print("   columns:", cols)

# S2 bad candidate refused, nothing written
n0 = rows()
r = rb.certify_content("t", None, items=BAD, retrieved_content=MATERIAL)
check("S2 planted number -> refused, nothing written", r["status"] == "certification_refused" and rows() == n0)

# S3 text only
n0 = rows()
r = rb.certify_content("t", WATER, retrieved_content=MATERIAL)
check("S3 text only -> refused (insufficient_checks), nothing written",
      r["status"] == "certification_refused" and "insufficient_checks" in r["reason"] and rows() == n0)

# S4 approval yes
n0 = rows()
r, _ = quiet(rb.request_human_approval, "t", None, retrieved_content=MATERIAL, items=GOOD, input_fn=lambda p: "yes")
check("S4 approve yes -> certified, verdict certifiable, one node",
      r["status"] == "certified" and r["detail"]["status"] == "certifiable" and rows() == n0 + 1)

# S5 approval no
n0 = rows()
r, _ = quiet(rb.request_human_approval, "t", None, retrieved_content=MATERIAL, items=GOOD, input_fn=lambda p: "no")
check("S5 approve no -> approval_denied, nothing written", r["status"] == "approval_denied" and rows() == n0)

# S6 refusal is final: prompt never shown
n0 = rows()
r, text = quiet(rb.request_human_approval, "t", None, retrieved_content=MATERIAL, items=BAD, input_fn=never_called)
check("S6 bad candidate -> refused without prompting", r["status"] == "certification_refused" and rows() == n0)

# S7 report content
check("S7 report lists checks NOT run and decisive fail",
      "Checks NOT run:" in text and "rival_consistency_contest" in text and "DECISIVE: number_not_in_quote" in text)

# S8 live DB untouched
check("S8 the live record's md5 unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
