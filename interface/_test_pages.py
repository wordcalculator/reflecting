"""Tests for showing catalogue and earlier answers on both pages (November 23): the wording route, a catalogue
question at Careful and For the record through the Talk routes, the test bench's route, and the pages' own handling,
read from the files. Search, drafting and the model are stand-ins that fail if called, so a catalogue answer is shown
to use none of them. On a scratch record and conversation log of their own; the live record's md5 is taken before
and after."""
import hashlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import server

core, S = server.core, server.S
rb, pr, L = server.rb, server.pr, server.core.L
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_pagestest.db")
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_pagestest_log.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(S.LIVE_DB)
for path in (SCRATCH, TEST_LOG):
    if os.path.exists(path):
        os.remove(path)
server.SERVICE["svc"] = core.open_service(SCRATCH, "scratch", TEST_LOG)
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def section(title, group):
    return {"text": "", "metadata": {"stable_id": title, "title": title, "group": group}}


STAND_IN = {"pilot_drafts": [section("Glossary", "Foundation"), section("Standard", "Making The Corpus")] * 2,
            "pilot_reference": [section("Council", None)], "pilot_history": [section("Log", None)]}


def refuse(*args, **kwargs):
    raise RuntimeError("search, drafting or the model was used")


pr.load_chunks = lambda collection=None: STAND_IN.get(collection, [])
pr.retrieve_pilot = refuse
rb.draft_items = refuse
rb._ollama_ask = refuse
client = server.app.test_client()


def wait(route, timeout=30):
    end = time.time() + timeout
    while time.time() < end:
        v = client.get(route).get_json()
        if v.get("state") in ("ready", "error", "decided"):
            return v
        time.sleep(0.2)
    return client.get(route).get_json()


def post(route, body, timeout=30):
    """Asks a question, waiting while the one working slot is still busy: the service marks an answer ready a
    moment before it frees the slot, so a question asked at once can be refused as busy (429)."""
    end = time.time() + timeout
    reply = client.post(route, json=body)
    while reply.status_code == 429 and time.time() < end:
        time.sleep(0.2)
        reply = client.post(route, json=body)
    return reply.get_json()


w = client.get("/api/wording").get_json()
check("P1 the wording route carries what Information says for catalogue and earlier answers, from labels.py",
      w["catalogue_sources"] == L.CATALOGUE_SOURCES and w["catalogue_checks"] == L.CATALOGUE_CHECKS
      and w["earlier_heading"] == L.EARLIER_HEADING and w["earlier_note"] == L.EARLIER_NOTE)
QUESTION = "how many documents are in the corpus"
c = wait("/api/answer/" + post("/api/talk/ask", {"question": QUESTION, "care": "careful"})["answer_id"])
check("P2 a catalogue question at Careful is answered by code, with no verdict and nothing approvable",
      c["state"] == "ready" and c["care"] == "careful" and c["mode"] == "catalogue" and c["verdict"] is None
      and c["text"].startswith(L.CATALOGUE_OPENING) and c["can_approve"] is False)
r = wait("/api/answer/" + post("/api/talk/ask", {"question": QUESTION, "care": "record"})["answer_id"])
decided = client.post("/api/draft/%s/decide" % r["answer_id"], json={"decision": "approve"})
check("P3 at For the record it is answered the same way, and approving it is refused",
      r["mode"] == "catalogue" and r["approvable_items"] == [] and decided.status_code == 409)
bench = post("/api/ask", {"question": QUESTION, "stage": "Drafts"})
b = wait("/api/draft/" + bench["draft_id"])
check("P4 the test bench's route returns the catalogue answer under its draft id, with no verdict",
      b["state"] == "ready" and b["text"].startswith(L.CATALOGUE_OPENING) and b["verdict"] is None and "draft_id" in b)
talk = open(os.path.join(HERE, "talk.html"), encoding="utf-8").read()
check("P5 the Talk page shows a catalogue answer from its text at every care level, with its own sources and checks "
      "wording, and offers no approval for it",
      'a.care === "talk" || a.mode === "catalogue"' in talk and "W.catalogue_sources" in talk
      and "W.catalogue_checks" in talk and 'a.mode !== "catalogue"' in talk)
check("P6 the Talk page shows the earlier answer a turn was given, under its heading and note",
      "a.earlier_answer" in talk and "W.earlier_heading" in talk and "W.earlier_note" in talk and "${g}${e}" in talk)
bench_page = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
check("P7 the test bench shows an answer with no verdict as a text card instead of reading verdict.status",
      "if (!verdict) {" in bench_page and bench_page.index("if (!verdict) {") < bench_page.index("verdict.status"))
check("P8 the live record's md5 is unchanged", md5_of(S.LIVE_DB) == live_before)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
