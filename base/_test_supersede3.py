"""A node that no longer verifies cannot be superseded (decision 34). The chain refuses any change, so the test
tampers on purpose by removing the two refusals from its own scratch record only; they return by themselves on the
next write. Checking only reads: a failed check is reported, never written. Runs with the real gate and stand-ins
only for the ledger and the narrative constraints; the live record's md5 is checked at the end."""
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
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_supersede3.db")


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
STORY = "The workshop had a leaking roof. The roof was repaired, and the workshop is dry now."
STORY2 = "The workshop had a leaking roof. The roof was repaired in spring, and the workshop is dry now."
MAT_A = [{"text": WATER}]
ITEMS_A = [{"sentence": WATER, "quote": WATER}]
MAT_B = [{"text": FREEZE}]
ITEMS_B = [{"sentence": FREEZE, "quote": FREEZE}]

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


def count_rows():
    """Every node in the scratch record, hidden ones included."""
    return len(rt.nodes(include_hidden=True))


def refused_by_database(node_id):
    """True when the record itself refuses to change a node, as it must."""
    conn = sqlite3.connect(SCRATCH)
    try:
        conn.execute("UPDATE nodes SET payload = '{}' WHERE node_id = ?", (node_id,))
        conn.commit()
    except sqlite3.DatabaseError as e:
        return "append-only" in str(e)
    finally:
        conn.close()
    return False


def tamper(node_id):
    """Changes a node's payload in this test's own scratch record, with its two refusals removed on purpose.
    The refusals come back on the next write, when write_node opens the record."""
    conn = sqlite3.connect(SCRATCH)
    conn.execute("DROP TRIGGER nodes_refuse_update")
    conn.execute("DROP TRIGGER nodes_refuse_delete")
    conn.execute("UPDATE nodes SET payload = ? WHERE node_id = ?", ('{"tampered": true}', node_id))
    conn.commit()
    conn.close()


# evidence node A: certify, check it verifies, then tamper with it
a_out, _ = quiet(rb.request_human_approval, "t", None, retrieved_content=MAT_A,
                 items=ITEMS_A, origin="retrieved", input_fn=answer_yes)
A = a_out.get("node_id")
check("1 evidence node A certifies and verifies; the record refuses to change it",
      a_out.get("status") == "certified" and rt.verify_node(A) is True and refused_by_database(A))

tamper(A)
chain = rt.verify_chain()
print("   chain after tampering with A:", chain)
check("2 A tampered: verify_node finds it, and the chain breaks at A",
      rt.verify_node(A) is False and not chain["intact"] and chain["breaks_at"] == rt.get_node(A)["seq"])

prompts.clear()
n0 = count_rows()
refused, _ = quiet(rb.supersede_content, A, "t", None, retrieved_content=MAT_B,
                   items=ITEMS_B, input_fn=answer_yes)
print("   refusal:", refused)
check("3 tampered evidence node -> supersession_refused, no prompt, nothing written, no link",
      refused.get("status") == "supersession_refused" and not prompts
      and count_rows() == n0 and not rt.superseded_by(A))
check("4 refusal detail says the node does not verify",
      "does not verify" in str(refused.get("detail")))

before = md5_of(SCRATCH)
rt.verify_node(A), rt.audit_integrity(), rt.verify_chain()
check("5 checking A writes nothing: the scratch record is byte for byte the same after every check",
      md5_of(SCRATCH) == before)

# narrative node N: attest, tamper, refuse
n_out, _ = quiet(rb.request_human_approval, "t", STORY, origin="narrative", input_fn=answer_yes)
N = n_out.get("node_id")
check("6 writing after the tamper restores the record's two refusals", refused_by_database(N))
tamper(N)
prompts.clear()
n1 = count_rows()
refused_n, _ = quiet(rb.supersede_content, N, "t", STORY2, origin="narrative", input_fn=answer_yes)
check("7 tampered narrative node -> supersession_refused, no prompt, nothing written, no link",
      n_out.get("status") == "attested_narrative"
      and refused_n.get("status") == "supersession_refused" and not prompts
      and count_rows() == n1 and not rt.superseded_by(N))

# control: an untampered evidence node still supersedes
c_out, _ = quiet(rb.request_human_approval, "t", None, retrieved_content=MAT_A,
                 items=ITEMS_A, origin="retrieved", input_fn=answer_yes)
C = c_out.get("node_id")
n2 = count_rows()
ok_sup, _ = quiet(rb.supersede_content, C, "t", None, retrieved_content=MAT_B,
                  items=ITEMS_B, input_fn=answer_yes)
check("8 an untampered node still supersedes: one new entry and one supersede node",
      ok_sup.get("status") == "superseded" and count_rows() == n2 + 2
      and rt.superseded_by(C) == ok_sup.get("new_node_id"))

audit = rt.audit_integrity()
print("   audit_integrity =", audit)
check("9 audit_integrity reports exactly the 2 tampered nodes, and the chain breaks at the first of them",
      audit["tamper_detected"] == 2 and audit["chain"]["breaks_at"] == rt.get_node(A)["seq"])

check("10 the live record's md5 is unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok_ in results if not ok_]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
