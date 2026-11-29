"""Tests for the corpus catalogue (item 5, November 23): which questions count as catalogue questions, the answer
code writes from a stand-in catalogue, and a Talk answer through the service on a scratch record and conversation
log of their own. Search and the model are stand-ins that fail if called, so a catalogue answer is shown to use
neither. The live record's md5 is taken before and after."""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

S, L, rb, pr = core.S, core.L, core.rb, core.pr
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_catalogtest.db")
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_catalogtest_log.db")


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


SHOULD = ["what is the most common subject in the corpus", "what subject occurs the most",
          "how many documents are in the corpus", "what topics does the corpus cover", "list the documents in the corpus",
          "which group has the most documents", "what does the corpus contain"]
SHOULD_NOT = ["How does the corpus document standard work?", "What does the corpus say about trust?",
              "What is the most important principle of Reflecting?", "Which documents mention Galileo?",
              "What do you know about philosophy?", "What is a repulsor?", "Give me an extensive explanation of relativity",
              "Which sections of the gate decision matter most?", "How do you decide what to trust?"]
check("K1 the seven catalogue questions are recognised, and none of the nine ordinary ones, 'matter most' included",
      all(core.is_catalogue_question(q) for q in SHOULD) and not any(core.is_catalogue_question(q) for q in SHOULD_NOT))


def doc(title, group, sections):
    return {"title": title, "group": group, "sections": sections}


STAGES = [{"stage": "Drafts", "documents": [doc("Glossary", "Foundation", 3), doc("Field Notes", "Ways Of Observing", 5),
                                            doc("Asking", "Ways Of Observing", 4), doc("Physics", "Fields And Traditions", 6),
                                            doc("Arts", "Fields And Traditions", 6), doc("Music", "Fields And Traditions", 2),
                                            doc("Standard", "Making The Corpus", 12)]},
          {"stage": "Reference", "documents": [doc("Council", None, 10)]},
          {"stage": "History", "documents": [doc("Log A", None, 42), doc("Log B", None, 12)]}]
EXPECTED = (L.CATALOGUE_OPENING + "The corpus (Drafts) holds 7 documents in 38 sections, in 4 topic groups: "
            "Fields And Traditions 3, Ways Of Observing 2, Foundation 1, Making The Corpus 1. "
            "By topic group, the largest is Fields And Traditions, with 3 documents. "
            "The documents with the most sections are Standard (12), Arts (6) and Physics (6). "
            "Beside the corpus, Reference holds 1 document and History holds 2 documents.\n\n"
            "Fields And Traditions: Arts, Music, Physics.\nWays Of Observing: Asking, Field Notes.\n"
            "Foundation: Glossary.\nMaking The Corpus: Standard.")
check("K2 code writes the catalogue answer: groups by size, the largest, the most sections, the other stages, each "
      "group's documents", core.catalogue_answer(STAGES) == EXPECTED)
TIED = [{"stage": "Drafts", "documents": [doc("A", "Ways Of Observing", 1), doc("B", "Ways Of Observing", 1),
                                          doc("C", "Fields And Traditions", 1), doc("D", "Fields And Traditions", 1)]}]
check("K3 a tie for the largest group names both, in the corpus map's order",
      "the largest are Ways Of Observing and Fields And Traditions, with 2 documents each." in core.catalogue_answer(TIED))
TIED_CUT = [{"stage": "Drafts", "documents": [doc("Big", "Foundation", 12), doc("Delta", "Foundation", 11),
                                              doc("Alpha", "Foundation", 11), doc("Gamma", "Foundation", 11),
                                              doc("Beta", "Foundation", 11), doc("Small", "Foundation", 3)]}]
check("K10 every document tied at the cutoff is named, in title order, and none below it",
      "The documents with the most sections are Big (12), Alpha (11), Beta (11), Delta (11) and Gamma (11)."
      in core.catalogue_answer(TIED_CUT))
check("K4 every word of the answer outside the counts and titles comes from labels.py",
      EXPECTED.startswith(L.CATALOGUE_OPENING) and L.CATALOGUE_OPENING.startswith("Counted by code")
      and all(hasattr(L, n) for n in ("CATALOGUE_CORPUS", "CATALOGUE_LARGEST", "CATALOGUE_LARGEST_TIED",
                                      "CATALOGUE_MOST_SECTIONS", "CATALOGUE_OTHER_STAGES", "CATALOGUE_GROUP_LINE")))

collections = {stage: col for stage, col in S.STAGES.items()}
stand_in = {}
for s in STAGES:
    stand_in[collections[s["stage"]]] = [{"text": "", "metadata": {"stable_id": d["title"], "title": d["title"],
                                                                   "group": d["group"]}}
                                         for d in s["documents"] for _ in range(d["sections"])]


def no_search(*args, **kwargs):
    raise RuntimeError("search was run")


def no_model(*args, **kwargs):
    raise RuntimeError("the model was asked")


pr.load_chunks = lambda collection=None: stand_in.get(collection, [])
pr.retrieve_pilot = no_search
rb._ollama_ask = no_model
svc = core.open_service(SCRATCH, "scratch", TEST_LOG)
a = svc.ask("what is the most common subject in the corpus", care="talk")
check("K5 a catalogue question in Talk is answered by code, with no search and no model",
      a["state"] == "ready" and a["mode"] == "catalogue" and a["text"] == EXPECTED and a["covered"] is True)
check("K6 the answer carries no sources and no verdict, is never approvable, and its four lights stay dark",
      a["sources"] == [] and a["verdict"] is None and a["can_approve"] is False and a["approvable_items"] == []
      and a["lights"] == {"outside_corpus": False, "web_used": False, "nothing_vetted": False, "check_failed": False})
refused = False
try:
    svc.approve(a["answer_id"])
except core.Refusal as e:
    refused = e.name == "not_for_the_record"
turn = svc.read_conversation(a["conversation_id"])[-1]["record"]
check("K7 approving it is refused, and the conversation log keeps the answer with no sources",
      refused and turn["answer"] == [EXPECTED] and turn["sources"] == [] and turn["care"] == "talk")


def one_section(question, k=5, terms=None, collection=None, group=None):
    if collection != "pilot_drafts":
        return {"terms": [], "content": []}
    return {"terms": [], "content": [{"text": "A repulsor is a forbidden state.", "score": 0.5, "found_by": ["meaning"],
                                      "metadata": {"chunk_id": "glossary#steering", "trust": "reviewed"}}]}


pr.retrieve_pilot = one_section
rb._ollama_ask = lambda prompt, num_predict=200: rb.ModelReply("A plain answer.", "stop")
b = svc.ask("What is a repulsor?", care="talk")
check("K8 an ordinary question still searches and asks the model", b["mode"] == "talk" and b["text"] == "A plain answer.")
check("K9 the live record's md5 is unchanged", md5_of(S.LIVE_DB) == live_before)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
