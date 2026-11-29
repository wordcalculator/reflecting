"""maker_core.py — the corpus-making tool's trust rule by front-matter label, and author-mode search.
Used by the question set. The service uses it only for relevance and the cleared list the test bench shows;
standing for the record is read from vouches in the chain (decision 33)."""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb

# A sentence certifies only when its quote comes from a source the person has vetted.
CLEARED_TRUST = {"author", "reviewed"}


def relevance(question, text):
    """Similarity of a text to the section question. Display only; it never decides anything."""
    return round(rb._rank_by_topic(question, [{"text": text}])[0][0], 3)


def check_item(topic, sentence, quote, content):
    """Runs the gate on one sentence and its quote, then applies the source trust rule."""
    verdict = rb.verify_candidate(topic, [{"sentence": sentence, "quote": quote}], "retrieved", content)
    item = verdict["items"][0]
    index = item["source_index"]
    meta = content[index]["metadata"] if index is not None else {}
    trust = meta.get("trust")
    trust_ok = trust in CLEARED_TRUST
    return {"sentence": sentence, "quote": quote, "item": item, "chunk_id": meta.get("chunk_id"),
            "trust": trust, "trust_ok": trust_ok, "certifiable": item["verdict"] == "pass" and trust_ok}


def find_support(topic, sentence, content, k=3):
    """Author mode: checks the k retrieved sentences closest to the person's sentence; returns every attempt, best first."""
    candidates = rb.split_evidence_sentences(content)
    ranked = rb._rank_by_topic(sentence, candidates)[:k]
    attempts = [check_item(topic, sentence, s["text"], content) for _, s in ranked]
    attempts.sort(key=lambda a: (a["item"]["verdict"] != "pass", not a["trust_ok"]))
    return attempts


def card(entry, question):
    """The text a person reads before deciding on one sentence."""
    item = entry["item"]
    decisive = (" (decisive: " + ", ".join(item["decisive"]) + ")") if item["decisive"] else ""
    return "\n".join([
        "SENTENCE: " + entry["sentence"],
        "QUOTE:    " + (entry["quote"] or "(none)"),
        "SOURCE:   %s (trust: %s)" % (entry["chunk_id"], entry["trust"]),
        "CHECKS:   " + ", ".join("%s=%s" % pair for pair in item["checks"].items()),
        "GATE:     " + item["verdict"].upper() + decisive,
        "TRUST:    " + ("cleared" if entry["trust_ok"] else "NOT cleared (the source must be vetted first)"),
        "RELEVANCE (display only): %.3f" % relevance(question, entry["quote"] or entry["sentence"]),
        "CERTIFIABLE: " + ("yes" if entry["certifiable"] else "no"),
    ])


if __name__ == "__main__":
    from pilot_retrieval import retrieve_pilot
    question = "What is the Witness?"
    content = retrieve_pilot(question)["content"]
    tests = [
        ("faithful", "The Witness is the fifth conversational voice in the sovereign local AI ecosystem."),
        ("fabricated", "The Witness stores all corpus content on Anthropic servers."),
        ("negation flipped", "The Witness panel is not opened deliberately."),
    ]
    for name, sentence in tests:
        print("== " + name)
        print(card(find_support(question, sentence, content)[0], question))
        print()
