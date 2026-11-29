"""Tests for decision 47 (November 24): Talk, with no stage chosen, takes History's meaning results only when
History's best scores above the best of Drafts and Reference, and never History's keyword hits. Careful and For the
record keep decision 31. Search and the model are stand-ins, so Qdrant is not searched and no model answers."""
import os
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core
import settings as S

rb, pr, G = core.rb, core.pr, core.G
results = []


def check(name, condition):
    results.append(bool(condition))
    print(("PASS " if condition else "FAIL ") + name)


searched = []
scores = {"pilot_drafts": 0.50, "pilot_reference": 0.40, "pilot_history": 0.62}


def entry(chunk_id, text, score, found_by):
    return {"text": text, "score": score, "found_by": found_by, "metadata": {"chunk_id": chunk_id}}


def staged_retrieve(question, k=5, terms=None, collection=None, group=None):
    """Each stage gives three meaning results below its best score, and a keyword hit on the defined term."""
    searched.append(collection)
    name = collection.replace("pilot_", "")
    best = scores[collection]
    content = [entry("%s#%d" % (name, i), "%s text %d" % (name.upper(), i), round(best - i / 100, 3), ["meaning"])
               for i in range(3)]
    content.append(entry("%s#keyword" % name, "%s KEYWORD" % name.upper(), None, ["keyword:repulsor"]))
    return {"terms": ["repulsor"], "content": content}


pr.retrieve_pilot = staged_retrieve
rb.load_key_terms = lambda: ["repulsor"]

# Decision 31 still holds for search_all, which Careful and For the record use.
searched.clear()
_, meaning, kept, _ = core.search_all("Why is a follow-up searched that way?")
check("TH01 search_all searches Drafts and Reference only, never History",
      sorted(searched) == ["pilot_drafts", "pilot_reference"]
      and all(e["metadata"]["stage"] != "History" for e in meaning + kept))
check("TH02 the setting names History as Talk's leading stage, and every stage at once is unchanged",
      getattr(S, "TALK_LEADING_STAGES", None) == ["History"] and S.ALL_AT_ONCE_STAGES == ["Drafts", "Reference"])

# History leads: its meaning results are merged by score, each saying its stage.
searched.clear()
terms, meaning, kept, _ = core.search_talk("Why is a follow-up searched that way?")
check("TH03 when History leads, Talk's search takes its meaning results, best first, each marked History",
      sorted(searched) == ["pilot_drafts", "pilot_history", "pilot_reference"]
      and [e["metadata"]["chunk_id"] for e in meaning[:3]] == ["history#0", "history#1", "history#2"]
      and all(e["metadata"]["stage"] == "History" for e in meaning[:3]))
check("TH04 the merged meaning results keep the usual cap", len(meaning) == S.MEANING_RESULTS)
check("TH05 History's keyword hits are never taken, and the corpus's are kept as before",
      all(e["metadata"]["chunk_id"] != "history#keyword" for e in meaning + kept)
      and {e["metadata"]["chunk_id"] for e in kept} == {"drafts#keyword", "reference#keyword"})

# History does not lead: Talk's search is exactly search_all's.
scores["pilot_history"] = 0.45
plain = core.search_all("What is a repulsor?")
check("TH06 when History scores below the corpus's best, nothing of it is taken",
      core.search_talk("What is a repulsor?") == plain)
scores["pilot_history"] = 0.50
check("TH07 a tie with the corpus's best is not leading, so nothing of History is taken",
      core.search_talk("What is a repulsor?") == core.search_all("What is a repulsor?"))
scores["pilot_history"] = 0.62

# A topic group keeps to Drafts.
searched.clear()
core.search_talk("Why is a follow-up searched that way?", "Foundation")
check("TH08 with a topic, Talk's search keeps to Drafts and never reaches History", searched == ["pilot_drafts"])


# Talk itself, through _finish_talk, with a stand-in for the service around it.
asked = []
rb._ollama_ask = lambda prompt, num_predict=200: asked.append(prompt) or "A plain answer."
G.as_text = lambda gist: ""


class Around:
    _lock = threading.Lock()

    def _earlier_answer(self, a):
        return None

    def _gist(self, a, chunks):
        return {}


def talk(question, stage=None, group=None):
    a = {"question": question, "stage": stage, "group": group, "care": "talk"}
    core.Service._finish_talk(Around(), a)
    return a


searched.clear()
a = talk("Why is a follow-up searched that way?")
check("TH09 a Talk answer where History leads is given History's sections, and they say their stage",
      a["state"] == "ready" and "HISTORY text 0" in asked[-1]
      and [c["metadata"]["chunk_id"] for c in a["chunks"] if c["metadata"].get("stage") == "History"]
      == ["history#0", "history#1", "history#2"])
check("TH10 Talk is never given a keyword hit from History", "HISTORY KEYWORD" not in asked[-1])
check("TH11 the Talk material still keeps to the margin of the best", "REFERENCE text" not in asked[-1])
searched.clear()
a = talk("Why is a follow-up searched that way?", stage="Drafts")
check("TH12 a chosen stage is searched alone, as before, and History is not reached",
      searched == ["pilot_drafts"] and "HISTORY" not in asked[-1])

print("\n%d of %d assertions passed" % (sum(results), len(results)))
