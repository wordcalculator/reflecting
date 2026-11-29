"""Tests for the Talk page's routes in interface/server.py, on a scratch record and a conversation log of their own.
Search, drafting and the model are stand-ins, so no model runs and Qdrant is not searched; the gate is the real one.
The test bench's own routes are checked to work as before. The live record's md5 is taken before and after."""
import hashlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import server

core, S = server.core, server.S
rb, rt, pr = server.rb, server.rt, server.pr
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_talktest.db")
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_talktest_log.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(S.LIVE_DB)
for path in (SCRATCH, TEST_LOG):
    if os.path.exists(path):
        os.remove(path)
server.SERVICE["svc"] = core.open_service(SCRATCH, "scratch", TEST_LOG)
rt.write_node("standing_glossary#steering", "Matty", "vouch", "Matty vouched for glossary#steering: for these tests",
              {"target": "glossary#steering", "voucher": "Matty", "rules_version": "decision-33",
               "reason": "for these tests", "check_again_by": None}, "standing")

DEFINITION = "A repulsor is a forbidden state the model moves away from, produced by negative restrictions."
state = {"delay": 0.0}


def fake_retrieve(question, k=5, terms=None, collection=None, group=None):
    if collection != "pilot_drafts" or "heron" in question:
        return {"terms": [], "content": []}
    return {"terms": ["repulsor"], "content": [
        {"text": DEFINITION, "score": 0.5, "found_by": ["meaning", "keyword:repulsor"],
         "metadata": {"chunk_id": "glossary#steering", "title": "Reflecting Glossary", "section": "Steering A Model",
                      "trust": "reviewed", "stage": "Drafts"}}]}


def fake_draft_items(topic, chunks, max_claims=4, ask=None, k=3):
    return {"mode": "claims", "origin": "retrieved", "items": [{"sentence": DEFINITION, "quote": DEFINITION}],
            "generation": {}}


asked = []


def fake_ollama(prompt, num_predict=200):
    asked.append(prompt)
    time.sleep(state["delay"])
    return "A plain answer from the stand-in model."


pr.retrieve_pilot = fake_retrieve
rb.draft_items = fake_draft_items
rb._ollama_ask = fake_ollama
client = server.app.test_client()
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def talk(question, **body):
    return client.post("/api/talk/ask", json=dict(body, question=question))


def wait(answer_id, timeout=60):
    end = time.time() + timeout
    while time.time() < end:
        v = client.get("/api/answer/" + answer_id).get_json()
        if v["state"] in ("ready", "error", "decided"):
            return v
        time.sleep(0.2)
    return client.get("/api/answer/" + answer_id).get_json()


w = client.get("/api/wording").get_json()
check("T1 the wording comes from labels.py: care levels, dials, bands with working ground, standings, lights, gist headings",
      w["care_levels"] == ["talk", "careful", "record"] and w["care"]["talk"]["name"] == "Talk"
      and w["bands"]["working_ground"] == "Working ground" and w["standing"]["vouched"] == "Vouched"
      and set(w["lights"]) == {"outside_corpus", "web_used", "nothing_vetted", "check_failed"}
      and w["gist_heading"] == core.L.GIST_HEADING and w["web_enabled"] is False)
check("T2 the wording carries no label-based rule for what is cleared",
      "cleared_trust" not in w and "author or reviewed" not in str(w))

a = wait(talk("What is a repulsor?").get_json()["answer_id"])
check("T3 Talk is the default: a plain answer with both dials, the lights, its sources and its gist",
      a["state"] == "ready" and a["care"] == "talk" and a["text"] == "A plain answer from the stand-in model."
      and a["familiarity"] and a["source_trust"] and a["lights"] is not None and a["gist"]["sentences"]
      and a["gist_heading"] == core.L.GIST_HEADING)
check("T4 the answer's source carries its standing read from the chain",
      [s["chunk_id"] for s in a["sources"]] == ["glossary#steering"] and a["sources"][0]["standing"] == "vouched")
b = wait(talk("And an attractor?", conversation_id=a["conversation_id"]).get_json()["answer_id"])
check("T5 a second question joins the same conversation, and its gist names the first",
      b["conversation_id"] == a["conversation_id"]
      and core.L.GIST_ASKED_HERE % "What is a repulsor?" in b["gist"]["sentences"])
h = client.get("/api/history").get_json()["conversations"]
mine = [c for c in h if c["conversation_id"] == a["conversation_id"]]
check("T6 History lists the conversation with its first question and two questions",
      mine and mine[0]["first_question"] == "What is a repulsor?" and mine[0]["questions"] == 2)
turns = client.get("/api/conversation/" + a["conversation_id"]).get_json()["turns"]
check("T7 a conversation reads back its turns, the gist kept only as commentary",
      len(turns) == 2 and turns[1]["record"]["question"] == "And an attractor?"
      and "gist_commentary" in turns[1]["record"] and "gist" not in turns[1]["record"])
c = wait(talk("What is a repulsor?", care="careful").get_json()["answer_id"])
check("T8 Careful runs the checks and offers nothing to approve",
      c["care"] == "careful" and c["verdict"] is not None and c["can_approve"] is False
      and c["gist_heading"] == core.L.GIST_HEADING_NOT_GIVEN)
r = wait(talk("What is a repulsor?", care="record").get_json()["answer_id"])
check("T9 For the record: a faithful sentence from a vouched source can be approved through the decide route",
      r["can_approve"] is True
      and client.post("/api/draft/%s/decide" % r["answer_id"], json={"decision": "approve"}).get_json()["status"]
      == "certified")
n = wait(talk("What is a blue heron?").get_json()["answer_id"])
check("T10 a question the corpus does not cover: no sources, and the outside-the-corpus light is on",
      n["covered"] is False and n["sources"] == [] and n["lights"]["outside_corpus"] is True)
check("T11 refusals: an empty question, an unknown care level, the web while off, an unknown conversation",
      talk("  ").status_code == 400 and talk("x", care="sloppy").status_code == 400
      and talk("x", web=True).status_code == 400 and talk("x", conversation_id="c-nope").status_code == 404
      and client.get("/api/conversation/c-nope").status_code == 404
      and client.get("/api/answer/nope").status_code == 404)
state["delay"] = 2.0
first = talk("What is a repulsor?")
second = talk("What is a repulsor?")
check("T12 one question at a time: a second while one is working is busy",
      first.status_code == 200 and second.status_code == 429)
wait(first.get_json()["answer_id"])
state["delay"] = 0.0
bench = client.post("/api/ask", json={"question": "What is a repulsor?", "stage": "Drafts"}).get_json()
v = wait(bench["draft_id"])
check("T13 the test bench's routes work as before: asked for the record, read back by draft id",
      v["state"] == "ready" and v["verdict"] is not None
      and "draft_id" in client.get("/api/draft/" + bench["draft_id"]).get_json())
page = client.get("/talk")
check("T14 /talk serves talk.html when it is present",
      page.status_code == (200 if os.path.exists(os.path.join(HERE, "talk.html")) else 404))
page.close()
check("T15 the live record's md5 is unchanged", md5_of(S.LIVE_DB) == live_before)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
