import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import server

LIVE_DB = os.path.expanduser("~/reflecting/tangle/record.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(LIVE_DB)
# The scratch conversation log the Talk page reads; this test must leave it exactly as it was.
SCRATCH_LOG = server.S.SCRATCH_LOG
log_before = md5_of(SCRATCH_LOG) if os.path.exists(SCRATCH_LOG) else None
client = server.app.test_client()
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def explore(question, stage, group=None):
    body = {"question": question, "stage": stage}
    if group:
        body["group"] = group
    return client.post("/api/explore", json=body)


# E1, E2 stages by plain name; the old collections are gone from both tabs
info = client.get("/api/info").get_json()
check("E1 info lists the stages Drafts and Reference, the four groups, and no old collection",
      info["stages"] == ["Drafts", "Reference", "History"] and len(info["groups"]) == 4
      and "collections" not in info and "explore_collections" not in info)
r = client.post("/api/ask", json={"question": "What is a repulsor?", "stage": "academic"})
check("E2 Ask refuses an old collection name -> 400", r.status_code == 400)

# E3, E4 input checks
check("E3 empty question -> 400", explore("   ", "Drafts").status_code == 400)
check("E4 unknown stage -> 400", explore("anything", "pilot_drafts").status_code == 400)

# E5, E6 with a fixed fake retrieval: 3 meaning results and 15 keyword-only results
real_retrieve = server.pr.retrieve_pilot


def fake_retrieve(question, k=5, terms=None, collection=None, group=None):
    content = [{"text": "m%d" % i, "score": 0.5, "metadata": {"chunk_id": "m%d" % i}, "found_by": ["meaning"]}
               for i in range(3)]
    for i in range(15):
        content.append({"text": "k%d" % i, "score": None, "metadata": {"chunk_id": "k%d" % i},
                        "found_by": ["keyword:t%d" % j for j in range(1 + i % 4)]})
    return {"terms": ["t0", "t1", "t2", "t3"], "content": content}


def empty_retrieve(question, k=5, terms=None, collection=None, group=None):
    return {"terms": [], "content": []}


server.pr.retrieve_pilot = fake_retrieve
v = explore("fixed", "Drafts").get_json()
kept = [s for s in v["sections"] if s["score"] is None]
check("E5 all meaning results kept, keyword-only capped at 10 by most terms matched",
      v["by_meaning"] == 3 and v["keyword_only_kept"] == 10 and v["keyword_only_dropped"] == 5
      and min(len(s["found_by"]) for s in kept) >= 2)
server.WORK_LOCK.acquire()
try:
    check("E6 Explore still answers while an Ask is running", explore("fixed", "Drafts").status_code == 200)
finally:
    server.WORK_LOCK.release()
server.pr.retrieve_pilot = empty_retrieve
v = explore("fixed", "Drafts", "Foundation").get_json()
check("E7 an empty scope is reported on screen, not widened",
      v["sections"] == [] and v["note"] and "not widened" in v["note"])
server.pr.retrieve_pilot = real_retrieve

# E8 to E12 real searches against Qdrant (read-only)
v = explore("What is a repulsor in prompt design?", "Drafts").get_json()
first = v["sections"][0]
check("E8 Drafts: repulsor question finds the glossary first, labelled reviewed (vetted Oct 29), group Foundation",
      first["chunk_id"] == "reflecting_glossary#steering-a-model" and first["trust"] == "reviewed"
      and first["group"] == "Foundation")
v = explore("What does the Skeptic do?", "Reference").get_json()
check("E9 Reference: sections carry pending_review trust and a document type",
      v["sections"] and all(s["trust"] == "pending_review" for s in v["sections"])
      and all(s["document_type"] for s in v["sections"]))
v = explore("What is a repulsor in prompt design?", "Drafts", "Foundation").get_json()
check("E10 group filter: every section is in Foundation, glossary still first",
      v["sections"] and all(s["group"] == "Foundation" for s in v["sections"])
      and v["sections"][0]["chunk_id"] == "reflecting_glossary#steering-a-model")
v = explore("What is a repulsor in prompt design?", "Drafts", "Fields And Traditions").get_json()
check("E11 group filter: every section is in Fields And Traditions and none is from the glossary",
      all(s["group"] == "Fields And Traditions" for s in v["sections"])
      and not any((s["chunk_id"] or "").startswith("reflecting_glossary") for s in v["sections"]))
present = {c["metadata"].get("group") for c in server.pr.load_chunks("pilot_drafts")}
check("E12 the groups offered are exactly the groups stored in pilot_drafts", present == set(info["groups"]))

# E13, E14 group input checks
check("E13 unknown group -> 400", explore("anything", "Drafts", "Nonsense").status_code == 400)
check("E14 a group on the Reference stage -> 400", explore("anything", "Reference", "Foundation").status_code == 400)

check("E16 Explore writes no turns: the scratch conversation log is unchanged", (md5_of(SCRATCH_LOG) if os.path.exists(SCRATCH_LOG) else None) == log_before)
check("E15 live record.db md5 unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
