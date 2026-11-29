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
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_gate4.db")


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

STORY = "The workshop had a leaking roof. The roof was repaired, and the workshop is dry now."
WATER = "Water boils at 100 degrees Celsius at sea level."
MATERIAL = [{"text": WATER}]
GOOD = [{"sentence": WATER, "quote": WATER}]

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


def action_of(node_id):
    conn = sqlite3.connect(SCRATCH)
    row = conn.execute("SELECT action FROM nodes WHERE node_id = ?", (node_id,)).fetchone()
    conn.close()
    return row[0] if row else None


ok_both = {
    "coherence": lambda t: {"score": 1.0, "detail": {"reason": "fake coherent"}},
    "consistency": lambda t: {"score": 1.0, "detail": {"contradictions": []}},
}

# verify_narrative
v = rb.verify_narrative("t", STORY, constraints=ok_both)
check("N1 narrative -> advisory_only, both checks run",
      v["status"] == "advisory_only" and v["checks_run"] == ["coherence", "consistency"] and v["items"] == [])

v = rb.verify_narrative("t", STORY, constraints={
    "coherence": ok_both["coherence"],
    "consistency": lambda t: {"score": None, "detail": "nothing compared"},
})
check("N2 a None score is recorded as not run, never a pass",
      "consistency" in v["checks_not_run"] and v["advisory"]["consistency"]["state"] == "not_run"
      and v["status"] == "advisory_only")

v = rb.verify_narrative("t", "   ", constraints=ok_both)
check("N3 empty text -> insufficient_checks", v["status"] == "insufficient_checks")


def boom(t):
    raise RuntimeError("model down")


v = rb.verify_narrative("t", STORY, constraints={"coherence": boom, "consistency": ok_both["consistency"]})
check("N4 a raising check is recorded as not run with its error",
      v["advisory"]["coherence"]["state"] == "not_run" and v["advisory"]["coherence"]["note"].startswith("error"))

v = rb.verify_narrative("t", STORY, constraints=ok_both)
report = rb.generate_approval_report("t", v)
check("N5 narrative report says advisory, shows text and checks not run",
      "ADVISORY ONLY" in report and "NOTE: narrative content." in report
      and "Narrative text:" in report and "Checks NOT run:" in report and "NOT evidence-certified" not in "")

# approval path with fake default checks
rb.narrative_coherence_constraint = ok_both["coherence"]
rb.narrative_consistency_constraint = ok_both["consistency"]

n0 = count_rows()
r, _ = quiet(rb.request_human_approval, "t", STORY, origin="narrative", input_fn=lambda p: "yes")
check("N6a attest yes -> attested_narrative, one node", r["status"] == "attested_narrative" and count_rows() == n0 + 1)
check("N6b node action is attested_narrative, not certified_entry", action_of(r["node_id"]) == "attested_narrative")
check("N6c verify_node true for the attested node", rt.verify_node(r["node_id"]) is True)

n0 = count_rows()
r, _ = quiet(rb.request_human_approval, "t", STORY, origin="narrative", input_fn=lambda p: "no")
check("N6d attest no -> approval_denied, nothing written", r["status"] == "approval_denied" and count_rows() == n0)

n0 = count_rows()
r, _ = quiet(rb.request_human_approval, "t", "  ", origin="narrative", input_fn=never_called)
check("N6e empty narrative -> refused without prompting", r["status"] == "certification_refused" and count_rows() == n0)

r = rb.certify_content("t", STORY, origin="narrative")
check("N7 certify_content direct, narrative -> attested_narrative", r["status"] == "attested_narrative")

# evidence path unchanged
r = rb.certify_content("t", None, retrieved_content=MATERIAL, items=GOOD)
check("N9 evidence path still certifies", r["status"] == "certified" and action_of(r["node_id"]) == "certified_entry")

# narrative_consistency_constraint: nothing compared is None, not 1.0
real_extract, real_compare = rb.extract_narrative_elements, rb.compare
rb.narrative_consistency_constraint = None  # force the test to reload the installed function
import importlib
importlib.reload(rb)
rb.extract_narrative_elements = lambda c: {
    "problem": {"present": True, "content": "a leaking roof", "citation": "a leaking roof"},
    "outcome": {"present": False},
}
check("N10a one element present -> score None", rb.narrative_consistency_constraint("x")["score"] is None)

rb.extract_narrative_elements = lambda c: {
    "problem": {"present": True, "content": "a leaking roof", "citation": "a"},
    "outcome": {"present": True, "content": "a dry workshop", "citation": "b"},
}
rb.compare = lambda a, b, relationship_type="claim_grounding", **k: (
    {"score": 0.1} if relationship_type == "pattern_instance" else {"score": 0.1})
check("N10b two elements, too dissimilar to compare -> score None", rb.narrative_consistency_constraint("x")["score"] is None)

rb.compare = lambda a, b, relationship_type="claim_grounding", **k: (
    {"score": 0.9} if relationship_type == "pattern_instance"
    else {"method": "entailment_fallback", "entailment_label": "contradiction"})
res = rb.narrative_consistency_constraint("x")
check("N10c compared and contradictory -> score 0.0", res["score"] == 0.0 and res["detail"]["contradictions"])

rb.compare = lambda a, b, relationship_type="claim_grounding", **k: (
    {"score": 0.9} if relationship_type == "pattern_instance"
    else {"method": "entailment_fallback", "entailment_label": "entailment"})
check("N10d compared and consistent -> score 1.0", rb.narrative_consistency_constraint("x")["score"] == 1.0)

check("S the live record's md5 unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
