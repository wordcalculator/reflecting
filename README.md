# Reflecting

Reflecting is a local question-and-answer system that answers from a small
vetted corpus and checks each sentence of an answer against its source
before anything enters a permanent record. It runs entirely on one machine,
on the CPU, with no cloud service for its core work.

Its working rule: a false certification costs fifty times more than a false
refusal. A check that does not run counts as a failure, and a refusal is final.

## Status

This is a single, finished release, published as a snapshot and archived.
It is not maintained, and issues will not be answered. You are welcome to
fork it and explore.

It works, and it has known limits, stated below. All 25 test suites pass
(405 assertions) on the machine it was built on.

## How it answers

A question can be asked at three levels of care:

- **Talk**: a conversational answer drawn from the corpus sections closest
  to the question. Nothing is checked, and nothing can be approved.
- **Careful**: the answer is drafted one sentence at a time, each tied to a
  quote from the material, and every sentence goes through the gate's checks.
  The checks are shown; nothing can be approved.
- **For the record**: as Careful, and a person may approve the sentences that
  passed every check and come from a cleared source. Only approved sentences
  are written to the record.

The gate checks each sentence against its quote: the quote must appear in
the material, two separate language-inference models must agree that the quote
entails the sentence, and the numbers must match, among other checks.

The record (tangle/) is append-only and hash-chained: each entry carries the
hash of the one before, so any change to past entries can be detected.

Every answer comes with an Information section: the sources it drew on and
their standing, what the checks found, and what the checks cannot catch.

## Known limits

- Talk answers are not checked. They can add or drop words beyond the
  material.
- Most of the corpus is drafted by an AI assistant and treated as working
  ground. Only the glossary has been vetted by a person.
- The release has no record: a fresh install starts with nothing vouched,
  so the Source trust dial reads working ground throughout.
- The interface is a web page served on your own machine. A desktop
  (PyQt6) window was planned but is not built.
- Web search is switched off in this version.
- It has been tested on one machine only. The code expects to live at
  ~/reflecting.
- The package versions are those of the machine it was built on; a fresh
  install has not been tried.
- Most of the code and corpus were written by an AI assistant (Claude) under
  the author's direction; the design, the decisions and the testing were
  the author's.

## What it needs

- Ubuntu 24.04 (tested; other Linux may work)
- Python 3.12
- Docker, for the Qdrant vector database (version 1.19.0)
- Ollama, with the Mistral model
- About 32 GB of memory was available when testing; less may work
- An internet connection once, to download the models

## Install

1. Put the code at ~/reflecting:

       git clone https://github.com/wordcalculator/reflecting ~/reflecting
       cd ~/reflecting

2. Install the Python packages:

       pip install -r requirements.txt

   On Ubuntu 24.04, pip refuses to install into the system Python unless
   you add --break-system-packages. That is how it was run here.

3. Install Ollama (https://ollama.com) and fetch the model:

       ollama pull mistral

4. Start Qdrant, on this machine only, at port 6335:

       docker run -d --name reflecting_qdrant --restart unless-stopped \
         -p 127.0.0.1:6335:6333 \
         -v ~/reflecting/qdrant_storage:/qdrant/storage \
         qdrant/qdrant:v1.19.0

5. Load the three stages. Each loader is a dry run by default; add --write
   to store:

       python3 corpus_pilot/ingest_drafts.py --write      # Drafts, the teaching corpus
       python3 corpus_pilot/ingest_sections.py --write    # Reference
       python3 corpus_pilot/ingest_history.py --write     # History, the decision logs

   The embedding model (all-MiniLM-L6-v2) and the two inference models
   (cross-encoder/nli-deberta-v3-xsmall and -large) download from Hugging
   Face on first use.

6. Run the test suites:

       for t in base/_test_*.py service/_test_*.py interface/_test_*.py tangle/_test_tangle.py; do
         printf "%-38s " "$t"; (cd "$(dirname "$t")" && python3 "$(basename "$t")" 2>&1 | tail -1)
       done

   Each should end "N of N assertions passed". base/_test_r3.py drafts
   with Mistral and may need a second run.

## Use

    ~/reflecting/start_talk.sh

This starts the server afresh on a scratch record and opens the Talk page
(http://127.0.0.1:5100/talk) in your default browser. It was tested in
Firefox; any modern browser should work. The test bench is at
http://127.0.0.1:5100/.

For a desktop icon, edit reflecting-talk.desktop, replacing YOUR_USER with
your user name, and copy it to ~/.local/share/applications/.

## What is where

- base/: the gate (reflecting_base.py) and its suites
- tangle/: the record, a hash chain
- service/: the rules every front end shares (core.py, CONTRACT.md),
  settings, wording, prompts, the gist and the conversation log
- interface/: the web server and its two pages
- corpus_pilot/: the corpus (drafts/, reference/), the decision logs
  (history/), the glossary vetting record, search and the loaders
- tests/ and docs/: the question set, the measurements and their results
- docs/code_map_20261124.md: every module, what it does, and what uses it

Every design decision, with its reasons, rejected alternatives and revisit
condition, is in corpus_pilot/history/decision_log_reflecting.md
(47 entries).

## Licences

- The code and tests: GNU General Public License version 3 (LICENSE).
- The corpus, decision logs, records and this README: Creative Commons
  Attribution 4.0 (LICENSE-CONTENT.md).

Credit: the Reflecting project.
