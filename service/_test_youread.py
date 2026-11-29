"""Tests for reading "you" as Reflecting in search (item 4, November 22): the reading itself, then retrieve_pilot with
a stand-in index whose scores are the ones measured on November 22, then the line coming from settings.py. No model
runs and Qdrant is not searched. The service opens on a scratch record of its own; the live record's md5 is taken
before and after."""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

S, pr = core.S, core.pr
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_youreadtest.db")
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_youreadtest_log.db")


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


read = pr.reflecting_reading
check("Y1 you, your, yours and yourself are read as Reflecting; a question without them gives None",
      read("What can you do?") == "What can Reflecting do?" and read("What is your record?") == "What is Reflecting's record?"
      and read("Is it yours?") == "Is it Reflecting's?" and read("You decide.") == "Reflecting decide."
      and read("Explain it yourself") == "Explain it Reflecting itself"
      and read("Young youths") is None and read("What is a repulsor?") is None)

# The stand-in index answers each wording with the scores measured on November 22 (Drafts, best three).
SCORES = {
    "What can you do?": [(0.166, "tacit#visible"), (0.155, "tacit#vocabulary"), (0.149, "tacit#alongside")],
    "What can Reflecting do?": [(0.638, "principles#move"), (0.608, "knows#what"), (0.559, "principles#teaching")],
    "How do you observe without concluding?": [(0.631, "observation#move"), (0.587, "observation#what"),
                                               (0.567, "observation#cycle")],
    "How do Reflecting observe without concluding?": [(0.669, "knows#stops"), (0.648, "principles#move"),
                                                      (0.613, "glossary#observation")],
    "Can you give me a bread recipe?": [(0.180, "contemplative#examen")],
    "Can Reflecting give me a bread recipe?": [(0.421, "principles#move")],
    "Can you explain relativity?": [(0.438, "physics#models")],
    "Can Reflecting explain relativity?": [(0.549, "principles#teaching")],
    "What is a repulsor?": [(0.700, "glossary#steering")],
    "Is your gate strict?": [(0.500, "shared#one"), (0.400, "asked#two")],
    "Is Reflecting's gate strict?": [(0.700, "shared#one"), (0.650, "read#two"), (0.620, "read#three"),
                                     (0.610, "read#four")],
}
calls = []


class _Node:
    def __init__(self, chunk_id):
        self.metadata = {"chunk_id": chunk_id}

    def get_content(self):
        return "text of " + self.metadata["chunk_id"]


class _Hit:
    def __init__(self, score, chunk_id):
        self.score, self.node = score, _Node(chunk_id)


class _Retriever:
    def retrieve(self, text):
        calls.append(text)
        return [_Hit(score, chunk_id) for score, chunk_id in SCORES.get(text, [])]


class _Index:
    def as_retriever(self, **args):
        return _Retriever()


pr.rb.get_index = lambda collection: _Index()
pr.load_chunks = lambda collection=None: []


def found(question):
    """The chunk ids retrieve_pilot returns, in its order, and whether each came from the Reflecting reading."""
    content = pr.retrieve_pilot(question, k=5, collection="pilot_drafts")["content"]
    return [e["metadata"]["chunk_id"] for e in content], [bool(e.get("read_as_reflecting")) for e in content]


ids, flags = found("What can you do?")
check("Y2 a question to Reflecting gets Reflecting's sections first, taking turns with the question as asked",
      ids == ["principles#move", "tacit#visible", "knows#what", "tacit#vocabulary", "principles#teaching"]
      and flags == [True, False, True, False, True])
ids, _ = found("How do you observe without concluding?")
check("Y3 a question where you means anyone keeps its right answer second",
      ids == ["knows#stops", "observation#move", "principles#move", "observation#what", "glossary#observation"])
calls.clear()
ids, flags = found("Can you give me a bread recipe?")
check("Y4 an off-corpus question read as Reflecting stays under the line and is left out; the answer is as today",
      ids == ["contemplative#examen"] and flags == [False] and "Can Reflecting give me a bread recipe?" in calls)
ids, _ = found("Can you explain relativity?")
check("Y5 relativity read as Reflecting (0.549) stays under the line too", ids == ["physics#models"])
calls.clear()
ids, _ = found("What is a repulsor?")
check("Y6 a question without you is searched once, exactly as today", calls == ["What is a repulsor?"]
      and ids == ["glossary#steering"])
ids, flags = found("Is your gate strict?")
check("Y7 a section found both ways is kept once, where it first comes up; a list that runs out lets the other fill",
      ids == ["shared#one", "asked#two", "read#two", "read#three", "read#four"]
      and flags == [True, False, True, True, True])

pr.READ_AS_REFLECTING_SCORE = 0.99
svc = core.open_service(SCRATCH, "scratch", TEST_LOG)
check("Y8 the service sets the line from settings.py when it opens",
      S.READ_AS_REFLECTING_SCORE == 0.60 and pr.READ_AS_REFLECTING_SCORE == S.READ_AS_REFLECTING_SCORE)
check("Y9 the live record's md5 is unchanged", md5_of(S.LIVE_DB) == live_before)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
