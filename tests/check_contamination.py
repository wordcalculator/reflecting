"""Decision 31, step 7: checks the teaching corpus for contamination by the project's own history and tests.
Read-only: it reads the stored sections and the question set, and writes nothing.
Checks Drafts and Reference, the stages searched at once; History may quote anything, because it is the record.
Scored now: test questions found word for word, and project names in a Working Example.
Reported for a person to read: close rewordings by meaning, coined glossary terms in a Working Example,
and Working Examples whose first sentence does not say they are illustrative."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, os.path.expanduser("~/reflecting/corpus_pilot"))
import reflecting_base as rb
import pilot_retrieval as pr

HERE = os.path.dirname(os.path.abspath(__file__))
SET = json.load(open(os.path.join(HERE, "question_set.json"), encoding="utf-8"))
CHECKED = {"Drafts": "pilot_drafts", "Reference": "pilot_reference"}
EXAMPLE_SECTION = "Working Example"
ILLUSTRATIVE_WORD = "illustrative"
# Names that mark a Working Example as retelling the project. Matched as whole words, capitals as written.
PROJECT_NAMES = ["Reflecting", "Reflector", "Claude", "Matty", "tangle", "2026"]
CLOSEST_SHOWN = 10
# Check 4 treats every glossary term as coined, except these. Ordinary words are left out, because they appear in
# any writing; names already found by check 2 are left out too.
ORDINARY = ["record", "Corpus", "Observation", "Inference", "Refusal", "Certified", "Attested", "Vetting", "Provenance",
            "Supersession", "Trust label", "Append-only", "Unscored", "Primary", "Positionality", "Designed exception",
            "Re-entry", "Reflector", "Reflecting", "Tangle"]
# Ordinary words that are also project names: matched only with capitals as written, so "the Witness" is reported
# and "a witness" is not. Every other coined term is matched whatever its capitals.
CAPITALISED = ["Witness", "Drift", "Charter", "Faithfulness", "Designer", "Harvester", "Skeptic", "Advocate",
               "Technician", "Synthesizer"]


def normal(text):
    """Lower case, punctuation as spaces, runs of spaces as one, so a copy is found however it is punctuated."""
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text.lower()).split())


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 20]


def whole_word(term, text, keep_case=False):
    pattern = r"\b%s\b" % r"\s+".join(re.escape(w) for w in term.split())
    return re.search(pattern, text, 0 if keep_case else re.IGNORECASE) is not None


# The scored check uses the same parts as the question-set runner. Known items (K01 quotes its own example on
# purpose) are shown in the meaning report, where a person reads them.
questions = [(q["id"], q["question"]) for part in ("retrieval", "gap", "gate") for q in SET.get(part, [])]
everyone = questions + [(q["id"], q["question"]) for q in SET.get("known", [])]
sections = []
for stage, collection in CHECKED.items():
    for c in pr.load_chunks(collection):
        meta = c["metadata"]
        sections.append({"stage": stage, "chunk_id": meta.get("chunk_id"), "section": meta.get("section"),
                         "text": c["text"]})
examples = [s for s in sections if s["section"] == EXAMPLE_SECTION]
print("Contamination check: %d test questions (%d with known items) against %d sections (%s), %d of them Working Examples\n"
      % (len(questions), len(everyone), len(sections), ", ".join("%s %d" % (st, sum(s["stage"] == st for s in sections))
                                                  for st in CHECKED), len(examples)))

print("SCORED 1: a test question found word for word (punctuation and capitals ignored)")
copies = [(qid, s["chunk_id"]) for qid, q in questions for s in sections if normal(q) in normal(s["text"])]
for qid, chunk_id in copies:
    print("  FOUND %s in %s" % (qid, chunk_id))
print("  %d found" % len(copies))

print("\nSCORED 2: a project name in a Working Example (%s)" % ", ".join(PROJECT_NAMES))
named = [(s["chunk_id"], name) for s in examples for name in PROJECT_NAMES if whole_word(name, s["text"], keep_case=True)]
for chunk_id, name in named:
    print("  FOUND %r in %s" % (name, chunk_id))
print("  %d found" % len(named))

print("\nREPORTED 3: corpus sentences closest in meaning to a test question (closest %d; no cutoff yet)" % CLOSEST_SHOWN)
model = rb.get_shared_embedding()._model
pool = [(s["chunk_id"], line) for s in sections for line in sentences(s["text"])]
q_vectors = model.encode([q for _, q in everyone], normalize_embeddings=True)
s_vectors = model.encode([line for _, line in pool], normalize_embeddings=True)
pairs = []
for i, (qid, _) in enumerate(everyone):
    scores = s_vectors @ q_vectors[i]
    best = int(scores.argmax())
    pairs.append((float(scores[best]), qid, pool[best][0], pool[best][1]))
for score, qid, chunk_id, line in sorted(pairs, reverse=True)[:CLOSEST_SHOWN]:
    print("  %.3f %-4s %s | %s" % (score, qid, chunk_id, line[:90]))

print("\nREPORTED 4: coined glossary terms in a Working Example (a person judges whether each belongs to the document's subject)")
glossary = rb.load_key_terms() or []
known = {t.lower() for t in glossary}
for word in ORDINARY + CAPITALISED:
    if word.lower() not in known:
        print("  NOTE: %r is listed in this script but is no longer in the glossary" % word)
left_out = {w.lower() for w in ORDINARY}
terms = [t for t in glossary if t.lower() not in left_out]
capital = {w.lower() for w in CAPITALISED}
used = [(s["chunk_id"], t) for s in examples for t in terms if whole_word(t, s["text"], keep_case=t.lower() in capital)]
for chunk_id, term in used:
    print("  %s: %s" % (chunk_id, term))
print("  %d found, from %d coined terms (%d of them matched with capitals) of %d in the glossary"
      % (len(used), len(terms), len([t for t in terms if t.lower() in capital]), len(glossary)))

print("\nREPORTED 5: Working Examples whose first sentence does not say %r (a person judges whether each really happened)"
      % ILLUSTRATIVE_WORD)
unlabelled = [s for s in examples if ILLUSTRATIVE_WORD not in (sentences(s["text"]) or [""])[0].lower()]
for s in unlabelled:
    print("  %s | %s" % (s["chunk_id"], s["text"].strip()[:80]))
print("  %d of %d" % (len(unlabelled), len(examples)))

print("\nSUMMARY: scored word for word %d, project names %d | reported closest %.3f, glossary terms %d, unlabelled %d of %d"
      % (len(copies), len(named), max(p[0] for p in pairs) if pairs else 0.0, len(used), len(unlabelled), len(examples)))
