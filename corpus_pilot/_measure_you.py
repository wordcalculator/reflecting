"""Read-only measurement for item 4 (November 22): what search finds for questions addressed to "you", first as
asked and then with "you" read as Reflecting. It searches Drafts and Reference, prints the three best meaning
results for each, and writes nothing. The last question uses "you" for anyone, to show what a plain swap would do."""
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/corpus_pilot"))
import pilot_retrieval as pr

QUESTIONS = ["What are you?", "What can you do?", "How do you decide what to trust?",
             "Can you make mistakes?", "What is your record?", "How do you observe without concluding?"]
SWAPS = [(r"\byourself\b", "Reflecting itself"), (r"\byours\b", "Reflecting's"),
         (r"\byour\b", "Reflecting's"), (r"\byou\b", "Reflecting")]


def as_reflecting(question):
    for pattern, word in SWAPS:
        question = re.sub(pattern, word, question, flags=re.IGNORECASE)
    return question


def top(question, collection):
    hits = pr.retrieve_pilot(question, k=3, collection=collection)["content"]
    meaning = sorted((h for h in hits if h["score"] is not None), key=lambda h: -h["score"])
    return ["%.3f %s" % (h["score"], h["metadata"]["chunk_id"]) for h in meaning[:3]]


for q in QUESTIONS:
    r = as_reflecting(q)
    print("\nASKED: %s\n READ: %s" % (q, r))
    for collection in ("pilot_drafts", "pilot_reference"):
        print("  %s" % collection)
        for label, text in (("asked", q), ("read ", r)):
            print("    %s  %s" % (label, " | ".join(top(text, collection))))
