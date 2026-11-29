"""pilot_retrieval.py — the search behind every answer: meaning search plus keyword hits, each tagged by how found.
Meaning search runs in a stage's Qdrant collection, keywords on rare terms; load_chunks reads a whole stage."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb
from llama_index.core.vector_stores import MetadataFilter, MetadataFilters

COLLECTION = "pilot_reference"
QUESTION_WORDS = {"what", "does", "where", "which", "when", "whom", "whose", "why", "how"}


def load_chunks(collection=COLLECTION):
    """Reads every stored section: its text and metadata, from the LlamaIndex payload."""
    points, _ = rb.get_qdrant_client().scroll(collection_name=collection, limit=10000,
                                              with_payload=True, with_vectors=False)
    chunks = []
    for p in points:
        node = json.loads(p.payload["_node_content"])
        chunks.append({"text": node["text"], "metadata": node.get("metadata", {})})
    return chunks


def keyword_search(term, chunks):
    """Sections whose text contains the term as a whole word, ignoring case."""
    pattern = re.compile(r"\b%s\b" % re.escape(term.lower()))
    return [c for c in chunks if pattern.search(c["text"].lower())]


def rare_terms(question, chunks, max_share=0.5):
    """Question words of 4+ letters that appear in at least one section and in no more than max_share of them."""
    terms = []
    for word in re.findall(r"[A-Za-z][A-Za-z_-]{3,}", question):
        lw = word.lower()
        if lw in rb._GATE_STOP or lw in QUESTION_WORDS or lw in terms:
            continue
        hits = len(keyword_search(lw, chunks))
        if 0 < hits <= max_share * len(chunks):
            terms.append(lw)
    return terms


# Item 4 (November 22): a question put to "you" is a question to Reflecting. Meaning search runs the question as
# asked and again with "you" read as Reflecting. The second reading joins only when its best score reaches this
# line, and then the two take turns. The service sets the line from settings.py when it opens.
READ_AS_REFLECTING_SCORE = 0.60
_YOU_WORDS = [(re.compile(r"\byourself\b", re.IGNORECASE), "Reflecting itself"),
              (re.compile(r"\byours\b", re.IGNORECASE), "Reflecting's"),
              (re.compile(r"\byour\b", re.IGNORECASE), "Reflecting's"),
              (re.compile(r"\byou\b", re.IGNORECASE), "Reflecting")]


def reflecting_reading(question):
    """The question with you, your, yours and yourself read as Reflecting, or None when it holds none of them."""
    asked = question or ""
    reading = asked
    for pattern, word in _YOU_WORDS:
        reading = pattern.sub(word, reading)
    return reading if reading != asked else None


def meaning_results(retriever, text, read_as_reflecting=False):
    """Meaning search for one wording, best first, in the shape retrieve_pilot returns. Entries found by the
    Reflecting reading say so with read_as_reflecting."""
    results = []
    for n in retriever.retrieve(text):
        entry = {"text": n.node.get_content(), "score": n.score, "metadata": n.node.metadata,
                 "found_by": ["meaning"]}
        if read_as_reflecting:
            entry["read_as_reflecting"] = True
        results.append(entry)
    results.sort(key=lambda e: -e["score"])
    return results


def take_turns(asked, read, k):
    """Up to k results, one from each list in turn, starting with the list whose best score is higher (the
    question as asked on a tie). A section found by both is kept once, where it first comes up; when one list
    runs out, the other fills the rest."""
    queues = [list(asked), list(read)]
    turn = 1 if read and (not asked or read[0]["score"] > asked[0]["score"]) else 0
    kept, seen = [], set()
    while len(kept) < k and (queues[0] or queues[1]):
        queue = queues[turn] if queues[turn] else queues[1 - turn]
        entry = queue.pop(0)
        if entry["metadata"]["chunk_id"] in seen:
            continue
        seen.add(entry["metadata"]["chunk_id"])
        kept.append(entry)
        turn = 1 - turn
    return kept


def retrieve_pilot(question, k=5, terms=None, collection=COLLECTION, group=None):
    """Meaning search plus keyword search. Each entry has text, score, metadata and found_by.
    With a group, both searches look only at sections of that group; nothing outside it is added.
    A question put to "you" is also searched with "you" read as Reflecting (reflecting_reading, take_turns)."""
    chunks = load_chunks(collection)
    retriever_args = {"similarity_top_k": k}
    if group:
        chunks = [c for c in chunks if c["metadata"].get("group") == group]
        retriever_args["filters"] = MetadataFilters(filters=[MetadataFilter(key="group", value=group)])
    terms = rare_terms(question, chunks) if terms is None else terms
    retriever = rb.get_index(collection).as_retriever(**retriever_args)
    meaning = meaning_results(retriever, question)
    reading = reflecting_reading(question)
    if reading:
        read = meaning_results(retriever, reading, read_as_reflecting=True)
        if read and read[0]["score"] >= READ_AS_REFLECTING_SCORE:
            meaning = take_turns(meaning, read, k)
    found = {}
    for entry in meaning:
        found[entry["metadata"]["chunk_id"]] = entry
    for term in terms:
        for c in keyword_search(term, chunks):
            entry = found.setdefault(c["metadata"]["chunk_id"],
                                     {"text": c["text"], "score": None, "metadata": c["metadata"], "found_by": []})
            entry["found_by"].append("keyword:" + term)
    return {"terms": terms, "content": list(found.values())}


if __name__ == "__main__":
    for q in ["What does the Skeptic do?", "Where is the Witness API key stored?", "What does a tangle node contain?"]:
        result = retrieve_pilot(q)
        print("%s   terms=%s" % (q, result["terms"]))
        for e in result["content"]:
            score = "%.3f" % e["score"] if e["score"] is not None else "  -  "
            print("   %s %-58s %s" % (score, e["metadata"]["chunk_id"], ",".join(e["found_by"])))
