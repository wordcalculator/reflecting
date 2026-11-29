import hashlib
import json
import os
import sqlite3
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import server

rb, rt, pr = server.rb, server.rt, server.pr
LIVE_DB = os.path.expanduser("~/reflecting/tangle/record.db")
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_uitest.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(LIVE_DB)
if os.path.exists(SCRATCH):
    os.remove(SCRATCH)
rt.DB_PATH = SCRATCH
rt.init_db()
# The scratch conversation log the Talk page reads; this test must leave it exactly as it was.
SCRATCH_LOG = server.S.SCRATCH_LOG
log_before = md5_of(SCRATCH_LOG) if os.path.exists(SCRATCH_LOG) else None
# The test's own conversation log, as the service and Talk suites have, so its questions stay out of it.
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_uitest_log.db")
if os.path.exists(TEST_LOG):
    os.remove(TEST_LOG)
server.SERVICE["svc"] = server.core.open_service(SCRATCH, "scratch", TEST_LOG)
# Decision 33: standing is read from vouch nodes in the chain; the stand-in section a person has vouched for.
rt.write_node("standing_copper#melting", "Matty", "vouch", "Matty vouched for copper#melting: for these tests",
              {"target": "copper#melting", "voucher": "Matty", "rules_version": "decision-33",
               "reason": "for these tests", "check_again_by": None}, "standing")

TEXT = ("Copper is a ductile metal with very high electrical conductivity, second only to "
        "silver among pure metals. Pure copper melts at about 1085 degrees Celsius.")
S2 = "Pure copper melts at about 1085 degrees Celsius."
GOOD = [{"sentence": S2, "quote": S2}]
BAD = [{"sentence": "Pure copper melts at about 1450 degrees Celsius.", "quote": S2}]

TEXT2 = "Silver is the best electrical conductor of all the pure metals at room temperature."
S3 = TEXT2
MIXED = [{"sentence": S2, "quote": S2}, {"sentence": S3, "quote": S3}]

state = {"items": GOOD, "delay": 0.0, "trust": "reviewed", "mixed": False}


def fake_retrieve(question, k=5, terms=None, collection=None, group=None):
    content = [{"text": TEXT, "score": 0.6, "found_by": ["meaning"],
                "metadata": {"chunk_id": "copper#melting" if state["trust"] == "reviewed" else "copper#unvetted",
                              "trust": state["trust"], "group": group}}]
    if state["mixed"]:
        content.append({"text": TEXT2, "score": 0.5, "found_by": ["meaning"],
                        "metadata": {"chunk_id": "silver#conductivity", "trust": "pending_review", "group": group}})
    return {"terms": [], "content": content}


def fake_draft_items(topic, chunks, max_claims=4, ask=None, k=3):
    time.sleep(state["delay"])
    return {"mode": "claims", "origin": "retrieved", "items": state["items"], "generation": {}}


pr.retrieve_pilot = fake_retrieve
rb.draft_items = fake_draft_items

client = server.app.test_client()
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def rows():
    conn = sqlite3.connect(SCRATCH)
    n = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    conn.close()
    return n


def ask(question="How hot does copper melt?", stage="Drafts", group=None):
    body = {"question": question, "stage": stage}
    if group:
        body["group"] = group
    return client.post("/api/ask", json=body)


def wait_ready(draft_id, timeout=120):
    end = time.time() + timeout
    while time.time() < end:
        v = client.get("/api/draft/" + draft_id).get_json()
        if v["state"] in ("ready", "error", "decided"):
            return v
        time.sleep(0.5)
    return client.get("/api/draft/" + draft_id).get_json()


def decide(draft_id, decision):
    return client.post("/api/draft/%s/decide" % draft_id, json={"decision": decision})


check("U1a empty question -> 400", ask(question="  ").status_code == 400)
check("U1b unknown stage -> 400", ask(stage="craftsman").status_code == 400)

# good draft from a cleared source: reject writes nothing, and cannot be decided twice
state.update(items=GOOD, trust="reviewed")
d1 = ask().get_json()["draft_id"]
v1 = wait_ready(d1)
check("U2 good draft from a reviewed source is certifiable and approvable",
      v1["state"] == "ready" and v1["verdict"]["status"] == "certifiable" and v1["can_approve"] is True)
check("U3 the gate reports all eight checks, including key terms, and every item carries exactly those checks",
      len(v1["verdict"]["checks_run"]) == 8 and "key_term_containment" in v1["verdict"]["checks_run"]
      and all(set(it["checks"]) == set(v1["verdict"]["checks_run"]) for it in v1["verdict"]["items"]))
check("U4 each item carries its source's trust and a relevance number",
      v1["trust"][0]["trust"] == "reviewed" and v1["trust"][0]["trust_ok"] is True
      and isinstance(v1["trust"][0]["relevance"], float))
n0 = rows()
r = decide(d1, "reject")
check("U5 reject -> 200 and nothing written", r.status_code == 200 and rows() == n0)
check("U6 deciding the same draft again -> 409", decide(d1, "approve").status_code == 409)

# good draft: approve writes exactly one node, and only once
d2 = ask().get_json()["draft_id"]
wait_ready(d2)
n0 = rows()
r = decide(d2, "approve")
check("U7 approve -> certified and exactly one new row",
      r.status_code == 200 and r.get_json()["status"] == "certified" and rows() == n0 + 1)
n1 = rows()
r = decide(d2, "approve")
check("U8 approving twice -> 409 and no second row", r.status_code == 409 and rows() == n1)

# the trust rule: the gate passes, but the source is a claude_draft
state.update(items=GOOD, trust="pending_review")
d3 = ask().get_json()["draft_id"]
v3 = wait_ready(d3)
check("U9 gate passes but the source is not cleared -> certifiable, not approvable",
      v3["verdict"]["status"] == "certifiable" and v3["trust"][0]["trust_ok"] is False and v3["can_approve"] is False)
n0 = rows()
r = decide(d3, "approve")
check("U10 forged approve with an uncleared source -> 409 and nothing written",
      r.status_code == 409 and "not cleared" in r.get_json()["error"] and rows() == n0)
check("U11 the uncleared draft can still be rejected", decide(d3, "reject").status_code == 200 and rows() == n0)

# bad draft: refused, no approve button, forged approve rejected, reject still works
state.update(items=BAD, trust="reviewed")
d4 = ask().get_json()["draft_id"]
v4 = wait_ready(d4)
check("U12 planted-number draft is refused and cannot be approved",
      v4["verdict"]["status"] == "refused" and v4["can_approve"] is False)
n0 = rows()
r = decide(d4, "approve")
check("U13 forged approve on a refused draft -> 409 and nothing written", r.status_code == 409 and rows() == n0)
check("U14 a refused draft can still be rejected", decide(d4, "reject").status_code == 200 and rows() == n0)

# scope: a group is carried to retrieval, and a group outside Drafts is refused
state.update(items=GOOD, trust="reviewed")
d5 = ask(group="Foundation").get_json()["draft_id"]
v5 = wait_ready(d5)
check("U15 an Ask with a group keeps the group", v5["group"] == "Foundation" and v5["state"] == "ready")
decide(d5, "reject")
check("U16 a group on the Reference stage -> 400", ask(stage="Reference", group="Foundation").status_code == 400)

# busy guard
state["delay"] = 3.0
first = ask()
second = ask()
check("U17 a second question while one is running -> 429", first.status_code == 200 and second.status_code == 429)
wait_ready(first.get_json()["draft_id"])
state["delay"] = 0.0

check("U18 unknown draft -> 404", client.get("/api/draft/doesnotexist").status_code == 404)

recs = client.get("/api/records").get_json()["records"]
check("U19 records list the one certified entry and it verifies",
      len(recs) == 2 and recs[0]["verified"] is True and recs[0]["action"] == "certified_entry"
      and recs[1]["action"] == "vouch")

# sentence by sentence: one sentence from a reviewed source, one from a claude_draft
state.update(items=MIXED, trust="reviewed", mixed=True)
d6 = ask().get_json()["draft_id"]
v6 = wait_ready(d6)
check("U22 a mixed draft: both pass the gate, only the reviewed one is approvable",
      v6["verdict"]["status"] == "certifiable" and v6["can_approve"] is False and v6["approvable_items"] == [0])


def approve_items(draft_id, items):
    return client.post("/api/draft/%s/decide" % draft_id, json={"decision": "approve", "items": items})


n0 = rows()
r = approve_items(d6, [1])
check("U23 approving the uncleared sentence -> 409 and nothing written",
      r.status_code == 409 and "not cleared" in r.get_json()["error"] and rows() == n0)
r = approve_items(d6, [0, 1])
check("U24 approving both, one uncleared -> 409 and nothing written", r.status_code == 409 and rows() == n0)
check("U25 an empty or malformed selection -> 400",
      approve_items(d6, []).status_code == 400 and approve_items(d6, ["0"]).status_code == 400)
check("U26 an unknown sentence number -> 400", approve_items(d6, [7]).status_code == 400 and rows() == n0)
r = approve_items(d6, [0])
conn = sqlite3.connect(SCRATCH)
content, payload = conn.execute(
    "SELECT content, payload FROM nodes ORDER BY seq DESC LIMIT 1").fetchone()
conn.close()
check("U27 approving only the cleared sentence certifies just that sentence, one new row",
      r.status_code == 200 and r.get_json()["status"] == "certified" and rows() == n0 + 1 and content == S2)
selection = json.loads(payload).get("verdict", {}).get("selection", {})
check("U28 the record keeps the selection: sentence 0 approved, sentence 1 left out",
      selection.get("approved") == [0] and selection.get("left_out") == [1])
check("U29 the draft cannot be approved again", approve_items(d6, [0]).status_code == 409 and rows() == n0 + 1)
state["mixed"] = False

# a refused draft with a selection is still refused
state.update(items=BAD, trust="reviewed")
d7 = ask().get_json()["draft_id"]
wait_ready(d7)
n0 = rows()
check("U30 selecting a sentence the gate refused -> 409 and nothing written",
      approve_items(d7, [0]).status_code == 409 and rows() == n0)
decide(d7, "reject")

recs = client.get("/api/records").get_json()["records"]
check("U31 records now hold two certified entries, both intact",
      len([x for x in recs if x["action"] == "certified_entry"]) == 2 and all(x["verified"] is True for x in recs))
page = client.get("/")
check("U20 index page is served", page.status_code == 200 and b"Reflecting" in page.data)
page.close()

check("U32 the scratch conversation log the Talk page reads is unchanged by this test", (md5_of(SCRATCH_LOG) if os.path.exists(SCRATCH_LOG) else None) == log_before)
check("U21 live record.db md5 unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
