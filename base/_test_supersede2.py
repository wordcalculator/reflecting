"""Supersession on the chain (decision 34): a correction is a new entry plus a supersede node that links old to new.
Neither entry is changed, both still verify, and the lineage is read from the chain. Runs on a scratch record of its
own, with the real gate and stand-ins only for the ledger and the narrative constraints; the live record is never
opened for writing, and its md5 is checked at the end."""
import contextlib
import hashlib
import io
import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
import reflecting_base as rb
import reflecting_tangle as rt

LIVE_DB = os.path.expanduser("~/reflecting/tangle/record.db")
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_supersede2.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(LIVE_DB)
if os.path.exists(SCRATCH):
    os.remove(SCRATCH)
rt.DB_PATH = SCRATCH
rt.init_db().close()

rb.log_constraint_prediction = lambda *a, **k: "stub_prediction"
rb.record_constraint_outcome = lambda *a, **k: None
rb.extract_narrative_consensus = lambda c, **k: {}
rb.narrative_coherence_constraint = lambda t, elements=None: {"score": 1.0, "detail": {"reason": "fake coherent"}}
rb.narrative_consistency_constraint = lambda t, elements=None: {"score": 1.0, "detail": {"contradictions": []}}
rb.narrative_citation_check = lambda t, elements=None: {"score": 1.0, "detail": {"reason": "fake citations"}}

WATER = "Water boils at 100 degrees Celsius at sea level."
FREEZE = "Water freezes at 0 degrees Celsius at sea level."
WRONG = "Water boils at 50 degrees Celsius at sea level."
STORY = "The workshop had a leaking roof. The roof was repaired, and the workshop is dry now."
STORY2 = "The workshop had a leaking roof. The roof was repaired in spring, and the workshop is dry now."
MAT_A = [{"text": WATER}]
ITEMS_A = [{"sentence": WATER, "quote": WATER}]
MAT_B = [{"text": FREEZE}]
ITEMS_B = [{"sentence": FREEZE, "quote": FREEZE}]
ITEMS_BAD = [{"sentence": WRONG, "quote": WATER}]

results = []
prompts = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = fn(*a, **k)
    return out, buf.getvalue()


def answer_yes(prompt):
    prompts.append(prompt)
    return "yes"


def answer_no(prompt):
    prompts.append(prompt)
    return "no"


def count_rows():
    """Every node in the scratch record, hidden ones included."""
    return len(rt.nodes(include_hidden=True))


def entries():
    """Entries only, leaving out the governance nodes (supersede, label, hide) that record changes of state."""
    return len([n for n in rt.nodes(include_hidden=True) if n["domain"] != "governance"])


def facts(node_id):
    """What a node was written with; supersession must leave all of it as it was."""
    n = rt.get_node(node_id)
    return (n["content"], n["payload"], n["hash"], n["created_at"], n["member"])


def link_nodes(old, new):
    return [n for n in rt.nodes(action="supersede", include_hidden=True)
            if n["payload"].get("superseded") == old and n["payload"].get("by") == new]


# 1 certify A
a_out, _ = quiet(rb.request_human_approval, "t", None, retrieved_content=MAT_A,
                 items=ITEMS_A, origin="retrieved", input_fn=answer_yes)
A = a_out.get("node_id")
check("1 A certifies and verifies", a_out.get("status") == "certified" and rt.verify_node(A) is True)
facts_a_before = facts(A)
n0, e0 = count_rows(), entries()

# 2 supersede A with B
sup, _ = quiet(rb.supersede_content, A, "t", None, retrieved_content=MAT_B,
               items=ITEMS_B, input_fn=answer_yes)
B = sup.get("new_node_id")
check("2 supersede -> superseded: one new entry and one supersede node, new id returned",
      sup.get("status") == "superseded" and B and entries() == e0 + 1 and count_rows() == n0 + 2)
print("   supersede result:", sup)

# 3 both verify, the chain is intact
audit = rt.audit_integrity()
print("   audit_integrity =", audit)
check("3 both entries verify; the chain is intact and every node verifies",
      rt.verify_node(A) is True and rt.verify_node(B) is True and audit["chain"]["intact"]
      and audit["tamper_detected"] == 0 and audit["verified"] == count_rows())

# 4 the link is a node in the chain
check("4 A is superseded by B, read from a supersede node that names both; B is current",
      rt.superseded_by(A) == B and not rt.superseded_by(B) and len(link_nodes(A, B)) == 1
      and set(link_nodes(A, B)[0]["parent_ids"]) == {A, B})

# 5 A unchanged
check("5 A's content, payload, hash, time and author are unchanged by supersession", facts(A) == facts_a_before)

# 6 no marker in either payload
check("6 neither payload carries a supersedes or superseded_by key",
      "supersedes" not in rt.get_node(B)["payload"] and "superseded_by" not in rt.get_node(B)["payload"]
      and "superseded_by" not in rt.get_node(A)["payload"])

# 7 predecessor
check("7 get_predecessor(B) returns A", rb.get_predecessor(B) == [A])

# 8 lineage
lineage = rb.get_current_version(A)
print("   get_current_version(A) =", repr(lineage)[:300])
check("8 get_current_version(A) leads to B", lineage.get("current_node_id") == B and lineage.get("lineage") == [A, B])

# 9 second supersession refused
prompts.clear()
n1 = count_rows()
again, _ = quiet(rb.supersede_content, A, "t", None, retrieved_content=MAT_B,
                 items=ITEMS_B, input_fn=answer_yes)
check("9 second supersession of A refused, no prompt, nothing written",
      again.get("status") == "supersession_refused" and not prompts and count_rows() == n1)

# 10 unknown id refused
prompts.clear()
unknown, _ = quiet(rb.supersede_content, "no_such_node", "t", None, retrieved_content=MAT_B,
                   items=ITEMS_B, input_fn=answer_yes)
check("10 unknown node id refused, no prompt, nothing written",
      unknown.get("status") == "supersession_refused" and not prompts and count_rows() == n1)

# 11 approval answered no
prompts.clear()
n2 = count_rows()
denied, _ = quiet(rb.supersede_content, B, "t", None, retrieved_content=MAT_A,
                  items=ITEMS_A, input_fn=answer_no)
check("11 answering no -> supersession_denied, B still current, nothing written",
      denied.get("status") == "supersession_denied" and not rt.superseded_by(B) and count_rows() == n2)

# 12 gate refuses the new text
prompts.clear()
refused, _ = quiet(rb.supersede_content, B, "t", None, retrieved_content=MAT_A,
                   items=ITEMS_BAD, input_fn=answer_yes)
check("12 gate-refused text -> supersession_denied, no prompt, nothing written, B still current",
      refused.get("status") == "supersession_denied" and not prompts
      and not rt.superseded_by(B) and count_rows() == n2)

# 13 narrative over evidence is refused before any prompt
prompts.clear()
narr_over_ev, _ = quiet(rb.supersede_content, B, "t", STORY, origin="narrative", input_fn=answer_yes)
print("   narrative over evidence: status =", narr_over_ev.get("status"), "| nodes added =", count_rows() - n2)
check("13 narrative over evidence -> supersession_refused, no prompt, nothing written, B still current",
      narr_over_ev.get("status") == "supersession_refused" and not prompts
      and count_rows() == n2 and not rt.superseded_by(B))

# 14 an action that cannot be superseded
test_node = rt.write_node("sess", "System", "test_write", "plain test node")
prompts.clear()
n3 = count_rows()
bad_action, _ = quiet(rb.supersede_content, test_node, "t", None, retrieved_content=MAT_A,
                      items=ITEMS_A, input_fn=answer_yes)
check("14 a test_write node cannot be superseded, no prompt, nothing written",
      bad_action.get("status") == "supersession_refused" and not prompts and count_rows() == n3)

# 15 narrative over narrative
n1_out, _ = quiet(rb.request_human_approval, "t", STORY, origin="narrative", input_fn=answer_yes)
N1 = n1_out.get("node_id")
prompts.clear()
n4, e4 = count_rows(), entries()
sup_n, _ = quiet(rb.supersede_content, N1, "t", STORY2, origin="narrative", input_fn=answer_yes)
N2 = sup_n.get("new_node_id")
print("   narrative supersede result:", sup_n)
check("15 narrative attested, then narrative over narrative -> superseded: one new entry and one supersede node",
      n1_out.get("status") == "attested_narrative" and sup_n.get("status") == "superseded"
      and N2 and entries() == e4 + 1 and count_rows() == n4 + 2)

# 16 narrative lineage and integrity
audit2 = rt.audit_integrity()
print("   audit_integrity =", audit2)
check("16 narrative pair verifies, linked by a supersede node, lineage resolves, chain intact",
      rt.verify_node(N1) is True and rt.verify_node(N2) is True
      and rt.superseded_by(N1) == N2 and not rt.superseded_by(N2) and len(link_nodes(N1, N2)) == 1
      and rb.get_predecessor(N2) == [N1]
      and rb.get_current_version(N1).get("current_node_id") == N2
      and "supersedes" not in rt.get_node(N2)["payload"] and "superseded_by" not in rt.get_node(N2)["payload"]
      and audit2["chain"]["intact"] and audit2["tamper_detected"] == 0 and audit2["verified"] == count_rows())

# 17 evidence over narrative is refused
prompts.clear()
n5 = count_rows()
ev_over_narr, _ = quiet(rb.supersede_content, N2, "t", None, retrieved_content=MAT_A,
                        items=ITEMS_A, input_fn=answer_yes)
check("17 evidence over narrative -> supersession_refused, no prompt, nothing written",
      ev_over_narr.get("status") == "supersession_refused" and not prompts and count_rows() == n5)

# 18 narrative answered no
prompts.clear()
no_narr, _ = quiet(rb.supersede_content, N2, "t", STORY, origin="narrative", input_fn=answer_no)
check("18 narrative answered no -> supersession_denied, N2 still current, nothing written",
      no_narr.get("status") == "supersession_denied" and not rt.superseded_by(N2) and count_rows() == n5)

check("19 the live record's md5 is unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok_ in results if not ok_]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
