"""Measures Talk's answers for item 7 (November 22): three questions, three times each, through the real service and
the real model. The record and the conversation log are copies of the scratch ones, so each answer's gist rests on
the same history Talk sees, and the scratch files themselves stay as they were. Each answer is printed with its
sources, its gist and two hints for the reader: gist numbers that reappear in the answer, and the word count.
The results are saved to docs/talk_measure_<label>_<date>.json for comparing runs.
Run with a label, such as before, after or margin. It refuses to overwrite an earlier result."""
import hashlib
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

S = core.S
LABEL = sys.argv[1] if len(sys.argv) > 1 else ""
if not re.fullmatch(r"[a-z0-9_]+", LABEL):
    sys.exit("Give a label of lowercase letters, digits or underscores, such as before, after or margin.")
OUT = os.path.join(S.HOME, "docs", "talk_measure_%s_%s.json" % (LABEL, time.strftime("%Y%m%d")))
if os.path.exists(OUT):
    sys.exit("STOP: %s already exists. Nothing run." % OUT)
RECORD = os.path.join(S.HOME, "tangle", "_scratch_talkmeasure.db")
LOG = os.path.join(S.HOME, "tangle", "_scratch_talkmeasure_log.db")
QUESTIONS = ["Give me an extensive explanation of relativity", "What can you do?", "How do you decide what to trust?"]
TRIALS = 3


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(S.LIVE_DB)
for source, copy in ((S.SCRATCH_DB, RECORD), (S.SCRATCH_LOG, LOG)):
    if os.path.exists(copy):
        os.remove(copy)
    if os.path.exists(source):
        shutil.copy2(source, copy)
svc = core.open_service(RECORD, "scratch", LOG)

runs = []
for question in QUESTIONS:
    for trial in range(1, TRIALS + 1):
        a = svc.ask(question, care="talk")
        gist = a.get("gist", {}).get("sentences", []) if a.get("gist") else []
        text = a.get("text") or a.get("error") or ""
        gist_numbers = set(re.findall(r"\d+", " ".join(gist)))
        echoed = sorted(n for n in gist_numbers if re.search(r"(?<!\d)%s(?!\d)" % n, text))
        run = {"question": question, "trial": trial, "state": a.get("state"), "covered": a.get("covered"),
               "sources": [s["chunk_id"] for s in a.get("sources", [])], "gist": gist, "answer": text,
               "words": len(text.split()), "gist_numbers_in_answer": echoed}
        runs.append(run)
        print("\n=== %s  (trial %d)  covered=%s  words=%d  gist numbers in answer: %s"
              % (question, trial, run["covered"], run["words"], ", ".join(echoed) or "none"))
        print("sources: %s" % (", ".join(run["sources"]) or "none"))
        print("gist: %s" % " | ".join(gist))
        print(text)

with open(OUT, "w", encoding="utf-8") as handle:
    json.dump({"label": LABEL, "prompts_md5": md5_of(os.path.join(HERE, "prompts.py")), "runs": runs}, handle, indent=1)
print("\nsaved: %s" % OUT)
print("live record md5 unchanged: %s" % (md5_of(S.LIVE_DB) == live_before))
