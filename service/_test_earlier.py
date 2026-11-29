"""Tests for giving Talk an earlier answer when a question refers back to it (option B, November 23): which questions
refer back, then Talk answers through the service on a scratch record and conversation log of their own, with search
and the model as stand-ins that remember the prompt they were given. The live record's md5 is taken before and after."""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

S, L, P, rb, pr = core.S, core.L, core.P, core.rb, core.pr
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_earliertest.db")
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_earliertest_log.db")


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


BACK = ["how about a story line for a presentation that models the 6 steps you just identified for me earlier in the "
        "conversation", "really good idea", "can you expand on that", "tell me more about the second step", "thanks",
        "go back to your last answer and shorten it"]
NOT_BACK = ["would you be able to give me an example of a good question and that same question as not good",
            "What is a repulsor?", "How do you decide what to trust?", "please talk to me about asking good questions",
            "what is the most common subject in the corpus", "Give me an extensive explanation of relativity"]
check("E1 the six references back are found, and none of the six others, 'that same question' included",
      all(core.refers_back(q) for q in BACK) and not any(core.refers_back(q) for q in NOT_BACK))

prompts = []


def model(prompt, num_predict=200):
    prompts.append(prompt)
    return rb.ModelReply("Answer %d: six steps for asking well." % len(prompts), "stop")


searched = []


def one_section(question, k=5, terms=None, collection=None, group=None):
    searched.append(question)
    if collection != "pilot_drafts" or "good idea" in question:
        return {"terms": [], "content": []}
    return {"terms": [], "content": [{"text": "A good question names its subject.", "score": 0.5, "found_by": ["meaning"],
                                      "metadata": {"chunk_id": "asking#name", "trust": "claude_draft", "stage": "Drafts"}}]}


pr.retrieve_pilot = one_section
rb._ollama_ask = model
svc = core.open_service(SCRATCH, "scratch", TEST_LOG)
first = svc.ask("please talk to me about asking good questions", care="talk")
cid = first["conversation_id"]
header = P.TALK_EARLIER.split("{answer}")[0]
check("E2 a question that does not refer back is asked exactly as before, with no earlier answer",
      header not in prompts[-1] and first["earlier_answer"] is None and first["text"] == "Answer 1: six steps for asking well.")
second = svc.ask("how about a story line that models the steps you just identified", care="talk", conversation_id=cid)
check("E3 a reference back gives the model the latest earlier answer, marked as earlier and unchecked",
      header in prompts[-1] and "Answer 1: six steps for asking well." in prompts[-1]
      and second["earlier_answer"]["text"] == "Answer 1: six steps for asking well.")
check("E4 the earlier answer is never part of the gist, and the gist heading is unchanged",
      "Answer 1" not in str(second["gist"]) and second["gist_heading"] == L.GIST_HEADING)
turns = svc.read_conversation(cid)
check("E5 the log keeps which earlier turn was given, by its turn id",
      turns[-1]["record"].get("earlier_turn_id") == turns[0].get("turn_id") and turns[0].get("turn_id"))
third = svc.ask("really good idea", care="talk", conversation_id=cid)
check("E6 a short acknowledgement takes the latest answer, the story line, and its sections",
      header in prompts[-1] and "Answer 2" in prompts[-1] and "Answer 1" not in prompts[-1]
      and third["covered"] is True and third["earlier_answer"]["turn_id"] == turns[-1].get("turn_id"))
check("E10 a question that refers back is searched with the earlier question's words (option C)",
      searched[-1] == "how about a story line that models the steps you just identified"
      and third["earlier_answer"]["question"] == "how about a story line that models the steps you just identified")
fresh = svc.ask("can you expand on that", care="talk")
check("E7 a reference back with no earlier answer in its conversation is asked as before",
      header not in prompts[-1] and fresh["earlier_answer"] is None)
check("E11 a question with no earlier answer is searched with its own words", searched[-1] == "can you expand on that")
long_text = "word " * 2000
svc.log.append(cid, {"question": "seeded", "care": "talk", "state": "ready", "answer": [long_text], "sources": []})
svc.ask("tell me more about the second step", care="talk", conversation_id=cid)
check("E8 an earlier answer is cut to TALK_EARLIER_CHARS", ("word " * 2000)[:S.TALK_EARLIER_CHARS] in prompts[-1]
      and long_text.strip() not in prompts[-1] and S.TALK_EARLIER_CHARS == 4000)
check("E9 the live record's md5 is unchanged", md5_of(S.LIVE_DB) == live_before)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
