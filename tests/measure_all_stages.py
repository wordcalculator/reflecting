"""Measures what searching every stage at once would do to retrieval, before the service is changed.
Read-only: it searches Drafts and Reference, merges the meaning results by score, and reports where each
question's expected document lands compared with Drafts alone. Nothing is written to Qdrant or any record."""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, os.path.expanduser("~/reflecting/corpus_pilot"))
import pilot_retrieval as pr

HERE = os.path.dirname(os.path.abspath(__file__))
SET = json.load(open(os.path.join(HERE, "question_set.json"), encoding="utf-8"))
STAGES = {"Drafts": "pilot_drafts", "Reference": "pilot_reference"}
TOP = SET["retrieval_top_n"]


def meaning(question, stage):
    """Meaning results from one stage, each as (score, stage, stable_id, chunk_id)."""
    content = pr.retrieve_pilot(question, k=5, collection=STAGES[stage])["content"]
    return [(e["score"], stage, e["metadata"].get("stable_id"), e["metadata"].get("chunk_id"))
            for e in content if e["score"] is not None]


def rank(hits, expect):
    ids = [h[2] for h in hits]
    return ids.index(expect) + 1 if expect in ids else None


print("Sections per stage: " + ", ".join("%s %d" % (s, len(pr.load_chunks(c))) for s, c in STAGES.items()))
print("\nRETRIEVAL: rank of the expected document, Drafts alone and every stage merged by score (top %d counts)" % TOP)
alone_ok = merged_ok = reference_in_top = 0
for item in SET["retrieval"]:
    drafts = sorted(meaning(item["question"], "Drafts"), key=lambda h: -h[0])
    merged = sorted(drafts + meaning(item["question"], "Reference"), key=lambda h: -h[0])
    r_alone, r_merged = rank(drafts, item["expect"]), rank(merged, item["expect"])
    alone_ok += r_alone is not None and r_alone <= TOP
    merged_ok += r_merged is not None and r_merged <= TOP
    ref = sum(1 for h in merged[:TOP] if h[1] == "Reference")
    reference_in_top += ref
    flag = "" if (r_merged or 99) <= TOP else "   <- falls out of the top %d" % TOP
    print("%-4s alone %-2s merged %-2s | Reference in top %d: %d | best Reference %.3f%s"
          % (item["id"], r_alone or "-", r_merged or "-", TOP, ref,
             max([h[0] for h in merged if h[1] == "Reference"] or [0.0]), flag))

print("\nGAP: best meaning score per stage for questions the corpus should not answer")
for item in SET["gap"]:
    d = max([h[0] for h in meaning(item["question"], "Drafts")] or [0.0])
    r = max([h[0] for h in meaning(item["question"], "Reference")] or [0.0])
    print("%-4s Drafts %.3f | Reference %.3f | %s" % (item["id"], d, r, item["question"]))

n = len(SET["retrieval"])
print("\nSUMMARY: Drafts alone %d of %d | every stage merged %d of %d | Reference sections in the top %d: %d of %d places"
      % (alone_ok, n, merged_ok, n, TOP, reference_in_top, n * TOP))
