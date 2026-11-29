"""Tests for trimming Talk's cut-off answers (November 22): trim_cut_answer on its own, then Talk answers through the
service, on a scratch record and a conversation log of their own. Search and the model are stand-ins, so no model
runs; the stand-in model returns an answer cut off mid-word, or a complete one. The live record's md5 is taken
before and after."""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

S, L, rb, pr = core.S, core.L, core.rb, core.pr
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_talkcuttest.db")
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_talkcuttest_log.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(S.LIVE_DB)
for path in (SCRATCH, TEST_LOG):
    if os.path.exists(path):
        os.remove(path)
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


CUT = L.TALK_CUT_SHORT
trim = core.trim_cut_answer
check("C1 a complete answer comes back exactly as it came",
      trim("Reflecting checks sentences. It refuses unfaithful ones.")
      == "Reflecting checks sentences. It refuses unfaithful ones." and trim("Is it faithful? Yes!") == "Is it faithful? Yes!")
check("C2 an answer cut mid-word is trimmed to its last full sentence and marked",
      trim("Reflecting checks sentences. It refuses unfaith") == "Reflecting checks sentences. " + CUT)
check("C3 a closing quotation mark after the full stop still ends the sentence",
      trim('He said "stop." Then the gate refu') == 'He said "stop." ' + CUT)
check("C4 a decimal point and a list number are not taken for sentence endings",
      trim("Copper melts at 1085.5 degrees. The gate checks 3") == "Copper melts at 1085.5 degrees. " + CUT
      and trim("Steps:\n1. Search the corpus.\n2. Draft each sentence.\n3")
      == "Steps:\n1. Search the corpus.\n2. Draft each sentence. " + CUT)
check("C5 an answer with no complete sentence is kept whole and marked, never emptied",
      trim("one long sentence without an end") == "one long sentence without an end " + CUT)
check("C6 the closing words come from labels.py", CUT == L.TALK_CUT_SHORT and CUT.startswith("(Cut short"))

DEFINITION = "A repulsor is a forbidden state the model moves away from, produced by negative restrictions."
reply = {"text": "", "done": "stop"}


def fake_retrieve(question, k=5, terms=None, collection=None, group=None):
    if collection != "pilot_drafts" or "heron" in question:
        return {"terms": [], "content": []}
    return {"terms": ["repulsor"], "content": [
        {"text": DEFINITION, "score": 0.5, "found_by": ["meaning", "keyword:repulsor"],
         "metadata": {"chunk_id": "glossary#steering", "title": "Reflecting Glossary", "section": "Steering A Model",
                      "trust": "reviewed", "stage": "Drafts"}}]}


pr.retrieve_pilot = fake_retrieve
real_ask = rb._ollama_ask
lengths = []


def fake_ollama(prompt, num_predict=200):
    lengths.append(num_predict)
    return rb.ModelReply(reply["text"], reply["done"])


rb._ollama_ask = fake_ollama
svc = core.open_service(SCRATCH, "scratch", TEST_LOG)

reply.update(text="A repulsor is a forbidden state. The model moves away from it because of negative restri",
             done="length")
a = svc.ask("What is a repulsor?", care="talk")
check("T1 a covered Talk answer cut off by the cap ends at its last full sentence, marked",
      a["state"] == "ready" and a["covered"] is True and a["text"] == "A repulsor is a forbidden state. " + CUT)
reply.update(text="Herons are wading birds. They hunt in shallow wat", done="length")
b = svc.ask("What is a blue heron?", care="talk")
check("T2 an answer the corpus does not cover keeps code's opening and gets the same clean ending",
      b["covered"] is False and b["text"] == L.NOT_COVERED_OPENING + "Herons are wading birds. " + CUT)
reply.update(text="A repulsor is a forbidden state the model moves away from.", done="stop")
c = svc.ask("What is a repulsor?", care="talk")
check("T3 a complete Talk answer is shown exactly as the model gave it",
      c["text"] == "A repulsor is a forbidden state the model moves away from.")
reply.update(text="Steps:\n1. Search the corpus.\n2. Draft each sentence", done="stop")
d = svc.ask("What is a repulsor?", care="talk")
check("T7 an answer the model finished on its own is shown whole, even when its last line has no full stop",
      d["text"] == "Steps:\n1. Search the corpus.\n2. Draft each sentence")
check("T8 a reply reads as plain text and carries its done_reason; only a length stop is trimmed",
      rb.ModelReply("abc", "stop") == "abc" and rb.ModelReply("abc", "stop").done_reason == "stop"
      and core.talk_ending("no full stop here") == "no full stop here"
      and core.talk_ending(rb.ModelReply("Done. Half", "length")) == "Done. " + CUT)
check("T5 Talk asks the model for the length set in settings.py, which is no limit",
      lengths == [S.TALK_NUM_PREDICT] * 4 and S.TALK_NUM_PREDICT == -1)
check("T6 drafting keeps its 200-token default", real_ask.__defaults__ == (200,))
check("T4 the live record's md5 is unchanged", md5_of(S.LIVE_DB) == live_before)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
