"""Phase 2, step 5: measures what the Familiarity dial would rest on, before any band is set (decision 24).
Read-only: it searches through the service's own functions, as a question with no stage chosen would,
and writes nothing. For each question it prints the best meaning score, whether a keyword hit is on a
term the glossary defines, and whether Talk's rule (decision 30) calls it covered.
Questions the corpus should answer are the retrieval items; those it should not are the gap items.
Items that name their own collection (R02 to R04, History) are searched in that stage alone."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/reflecting/service"))
import core
import settings as S

SET = json.load(open(os.path.join(HERE, "question_set.json"), encoding="utf-8"))
STAGE_OF = {collection: stage for stage, collection in S.STAGES.items()}


def measure(item):
    stage = STAGE_OF.get(item.get("collection"))
    if stage:
        _, meaning, kept, _ = core.search(item["question"], stage)
    else:
        _, meaning, kept, _ = core.search_all(item["question"])
    chosen, covered, best = core.talk_material(meaning, kept)
    defined = any(e["score"] is None for e in chosen)
    return best, defined, covered, stage or "at once"


rows = []
for part, should in (("retrieval", True), ("gap", False)):
    for item in SET[part]:
        best, defined, covered, where = measure(item)
        rows.append((part, item["id"], best, defined, covered, should, where))

print("Familiarity measurement: best meaning score, a defined-term keyword hit, and Talk's covered verdict")
print("Talk's covered score now: %.2f\n" % S.TALK_COVERED_SCORE)
for part, qid, best, defined, covered, should, where in sorted(rows, key=lambda r: -r[2]):
    agrees = "ok" if covered == should else "DISAGREES"
    print("  %-9s %-4s best %.3f  defined-term hit %-3s  covered %-3s  %-9s %s"
          % (part, qid, best, "yes" if defined else "no", "yes" if covered else "no", agrees, where))

answer = [r[2] for r in rows if r[5]]
gap = [r[2] for r in rows if not r[5]]
print("\nShould answer (%d): lowest best score %.3f, highest %.3f" % (len(answer), min(answer), max(answer)))
print("Should not answer (%d): lowest best score %.3f, highest %.3f" % (len(gap), min(gap), max(gap)))
print("Space between them: %.3f (highest should-not %.3f, lowest should %.3f)" % (min(answer) - max(gap), max(gap), min(answer)))
print("Talk's verdict agrees with the set on %d of %d questions"
      % (sum(1 for r in rows if r[4] == r[5]), len(rows)))
