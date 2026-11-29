"""Collects a sample of real Careful answers for measuring the gate, through the running Talk server.

Asks each question below at the Careful level, in a new conversation, one at a time, and saves every drafted
sentence with its quote, its source and the gate's verdict to one JSON file. Careful writes nothing to the
record; each question adds one turn to the conversation log, as asking on the Talk page does. The questions
cover the corpus's documents, so the sample is not drawn from one corner of it.
Run from ~/reflecting while the Talk server is running:
    python3 base/_collect_careful.py ~/reflecting_careful_sample_20261115.json
"""
import json
import sys
import time
import urllib.request

BASE = "http://127.0.0.1:5100"
QUESTIONS = [
    "What is tacit knowledge?",
    "How does Socratic questioning work?",
    "What are the steps of the scientific method?",
    "What is a heuristic, and how can it fail?",
    "How should uncertainty be stated?",
    "How should a source or a testimony be weighed?",
    "What happens when a corpus document is vetted?",
    "What does the corpus say about the ethics of observation?",
    "How is a learner observed?",
    "How does physics observe the world?",
    "What does the corpus say about mathematical proof?",
    "How does chemistry observe?",
    "What happens when a measure becomes a target?",
    "What is ontological security?",
    "What does the council witness do?",
    "How does a council deliberate?",
    "What are Reflecting's principles?",
    "How does Reflecting check itself?",
    "What sections must a corpus document have?",
    "What can be learned from failure?",
    "What is the difference between dialogue and debate?",
    "What kinds of inference are there?",
]


def post(path, body):
    request = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(request))


def get(path):
    return json.load(urllib.request.urlopen(BASE + path))


def ask_careful(question):
    """The finished answer to one Careful question, waiting up to ten minutes."""
    answer_id = post("/api/talk/ask", {"question": question, "care": "careful"})["answer_id"]
    for _ in range(300):
        answer = get("/api/answer/" + answer_id)
        if answer["state"] in ("ready", "error", "decided"):
            return answer
        print(".", end="", flush=True)
        time.sleep(2)
    return get("/api/answer/" + answer_id)


if len(sys.argv) != 2:
    sys.exit("Give the file to save the sample in, for example: python3 base/_collect_careful.py ~/sample.json")
out_path = sys.argv[1]
print("server answers: %s" % urllib.request.urlopen(BASE + "/api/wording").status)
items = []
for number, question in enumerate(QUESTIONS, 1):
    print("%2d/%d %s " % (number, len(QUESTIONS), question), end="", flush=True)
    answer = ask_careful(question)
    if answer["state"] != "ready":
        print(" %s: %s" % (answer["state"], answer.get("error")))
        continue
    trust = {t["index"]: t for t in (answer.get("trust") or [])}
    verdict = answer.get("verdict") or {}
    for it in verdict.get("items", []):
        items.append({"question": question, "sentence": it.get("sentence"), "quote": it.get("quote"),
                      "verdict": it.get("verdict"), "checks": it.get("checks"),
                      "chunk_id": trust.get(it.get("index"), {}).get("chunk_id"),
                      "answer_status": verdict.get("status"), "elapsed": answer.get("elapsed")})
    print(" %s, %d sentences, %ds" % (verdict.get("status"), len(verdict.get("items", [])), answer.get("elapsed")))
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(items, handle, indent=1, ensure_ascii=False)
print("saved %d sentences from %d questions to %s" % (len(items), len(QUESTIONS), out_path))
