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
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_gate3.db")
JOBS = os.path.expanduser("~/reflecting/tangle/_scratch_jobs")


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
rb.JOB_STAGING_ROOT = JOBS
os.makedirs(os.path.join(JOBS, "testjob"), exist_ok=True)
with open(os.path.join(JOBS, "testjob", "draft.txt"), "w") as f:
    f.write("Water boils at 100 degrees Celsius at sea level.")

MATERIAL = [
    {"text": "The Moon orbits the Earth once every 27.3 days. It has no atmosphere to speak of."},
    {"text": "Water boils at 100 degrees Celsius at sea level."},
]
WATER = "Water boils at 100 degrees Celsius at sea level."
MOON = "The Moon orbits the Earth once every 27.3 days."
GOOD_WATER = [{"sentence": WATER, "quote": WATER}]
GOOD_MOON = [{"sentence": MOON, "quote": MOON}]
BAD = [{"sentence": "Water boils at 90 degrees Celsius at sea level.", "quote": WATER}]

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = fn(*a, **k)
    return out, buf.getvalue()


def never_called(prompt):
    raise AssertionError("prompt must not be shown for a refusal")


def count_rows():
    conn = sqlite3.connect(SCRATCH)
    n = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    conn.close()
    return n


def superseded_by(node_id):
    """Read from the chain's supersede nodes (decision 34), never from a column."""
    return rt.superseded_by(node_id) if rt.get_node(node_id) else "NO_ROW"


def verify_ok(vn):
    return vn is True or (isinstance(vn, dict) and vn.get("valid") is True)


# P1-P3 promote_job_content
n0 = count_rows()
r = rb.promote_job_content("testjob", "draft.txt", "t", retrieved_content=MATERIAL, items=GOOD_WATER)
check("P1 promote with certificates -> certified", r["status"] == "certified" and count_rows() == n0 + 1)

n0 = count_rows()
r = rb.promote_job_content("testjob", "draft.txt", "t", retrieved_content=MATERIAL)
check("P2 promote text only -> refused, nothing written",
      r["status"] == "certification_refused" and "insufficient_checks" in r["reason"] and count_rows() == n0)

r = rb.promote_job_content("testjob", "nope.txt", "t", retrieved_content=MATERIAL)
check("P3 promote missing file -> error", "error" in r)

# U1-U3 supersession
old = rb.certify_content("t", None, retrieved_content=MATERIAL, items=GOOD_MOON)
check("U0 old node certified", old["status"] == "certified")
old_id = old["node_id"]

r, _ = quiet(rb.supersede_content, old_id, "t", None, retrieved_content=MATERIAL,
             items=GOOD_WATER, input_fn=lambda p: "yes")
check("U1 supersede with certificates -> superseded", r["status"] == "superseded")
new_id = r.get("new_node_id")
check("U1 old node's superseded_by points to the new node", superseded_by(old_id) == new_id)

vo, vn = rt.verify_node(old_id), rt.verify_node(new_id)
print("   verify_node(old) =", repr(vo))
print("   verify_node(new) =", repr(vn))
check("U2 verify_node true for BOTH nodes", verify_ok(vo) and verify_ok(vn))

pred = rb.get_predecessor(new_id)
print("   get_predecessor(new) =", repr(pred)[:200])
check("U3 get_predecessor(new) names the old node", old_id in str(pred))

# U4 bad replacement is denied and leaves the old node unlinked
old2 = rb.certify_content("t", None, retrieved_content=MATERIAL, items=GOOD_MOON)
n0 = count_rows()
r, _ = quiet(rb.supersede_content, old2["node_id"], "t", None, retrieved_content=MATERIAL,
             items=BAD, input_fn=never_called)
check("U4 bad replacement -> supersession_denied, no node, old unlinked",
      r["status"] == "supersession_denied" and count_rows() == n0 and superseded_by(old2["node_id"]) in (None, ""))

# U5 already superseded
r, _ = quiet(rb.supersede_content, old_id, "t", None, retrieved_content=MATERIAL,
             items=GOOD_WATER, input_fn=never_called)
check("U5 already superseded -> supersession_refused", r["status"] == "supersession_refused")

# informational: scratch chain integrity
try:
    print("   audit_integrity(scratch) =", repr(rt.audit_integrity())[:300])
except Exception as e:
    print("   audit_integrity raised:", e)

check("S the live record's md5 unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
