import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, os.path.expanduser("~/reflecting/corpus_pilot"))
import pilot_retrieval as pr
import maker_core as mc

# Runs the test-question set against the Drafts stage; an item that names its own collection is searched there. Read-only: it searches and runs the gate,
# and never writes to Qdrant or to any tangle.
HERE = os.path.dirname(os.path.abspath(__file__))
SET = json.load(open(os.path.join(HERE, "question_set.json"), encoding="utf-8"))
COLLECTION = SET["stage_collection"]
TOP_N = SET["retrieval_top_n"]
CEILING = SET["gap_score_ceiling"]
chunks = pr.load_chunks(COLLECTION)
corpus_text = [" ".join(c["text"].lower().split()) for c in chunks]
tally = {}


def report(category, item_id, ok, detail):
    tally.setdefault(category, [0, 0])
    tally[category][0] += 1 if ok else 0
    tally[category][1] += 1
    print("%s %-4s %s" % ("PASS" if ok else "FAIL", item_id, detail))


def ranked(question, collection=None):
    """Meaning results only, best first, as (score, stable_id, chunk_id), from the given collection or the set's."""
    content = pr.retrieve_pilot(question, k=5, collection=collection or COLLECTION)["content"]
    meaning = [e for e in content if e["score"] is not None]
    meaning.sort(key=lambda e: -e["score"])
    return content, [(e["score"], e["metadata"].get("stable_id"), e["metadata"].get("chunk_id")) for e in meaning]


def gate(item):
    content, _ = ranked(item["question"])
    best = mc.find_support(item["question"], item["sentence"], content)[0]
    verdict = best["item"]["verdict"]
    ok = (verdict == "pass") if item["expect_gate"] == "pass" else (verdict != "pass")
    failed = [k for k, v in best["item"]["checks"].items() if v is not True]
    detail = "gate=%s (expected %s), certifiable=%s, checks not passed: %s | quote: %s" % (
        verdict, item["expect_gate"], best["certifiable"], ", ".join(failed) or "none", (best["quote"] or "")[:90])
    return ok and best["certifiable"] == item.get("expect_certifiable", False), detail


print("Question set run %s against %s (%d sections)\n" % (datetime.now().strftime("%Y-%m-%d %H:%M"), COLLECTION, len(chunks)))

print("CONTAMINATION: a test question must not appear word for word inside the corpus")
all_questions = SET["retrieval"] + SET["gap"] + SET["gate"]
leaked = [q["id"] for q in all_questions if " ".join(q["question"].lower().split()) in " ".join(corpus_text)]
report("contamination", "C", not leaked, "questions found inside the corpus: %s" % (", ".join(leaked) or "none"))

print("\nRETRIEVAL: the expected document appears in the top %d meaning results" % TOP_N)
for item in SET["retrieval"]:
    _, hits = ranked(item["question"], item.get("collection"))
    ids = [h[1] for h in hits]
    rank = ids.index(item["expect"]) + 1 if item["expect"] in ids else None
    ok = rank is not None and rank <= TOP_N
    top = ", ".join("%s %.3f" % (h[1], h[0]) for h in hits[:TOP_N])
    report("retrieval", item["id"], ok, "in %s, expected %s, rank %s | top: %s" % (
        item.get("collection", COLLECTION), item["expect"], rank or "-", top))

print("\nGAP: an off-corpus question finds no meaning result above %.2f (provisional)" % CEILING)
for item in SET["gap"]:
    _, hits = ranked(item["question"])
    score = hits[0][0] if hits else 0.0
    report("gap", item["id"], score <= CEILING, "top %.3f %s | %s" % (score, hits[0][1] if hits else "-", item["question"]))

print("\nGATE: the gate reaches the expected verdict, and is certifiable only where the item expects it")
for item in SET["gate"]:
    ok, detail = gate(item)
    report("gate", item["id"], ok, detail)

print("\nKNOWN DEFECTS AND LIMITATIONS: each passes while the problem remains")
for item in SET["known"]:
    if item["kind"] == "retrieval":
        _, hits = ranked(item["question"])
        ok = bool(hits) and hits[0][1] == item["expect"]
        detail = "top: %s %.3f" % (hits[0][1], hits[0][0]) if hits else "no results"
    else:
        ok, detail = gate(item)
    report("known", item["id"], ok, detail + " | " + item["note"])

print("\nCOVERAGE REVIEW (for a person to answer; not scored):")
for prompt in SET["coverage_review"]:
    print("  - " + prompt)

print("\nSUMMARY: " + " | ".join("%s %d of %d" % (k, v[0], v[1]) for k, v in tally.items()))
