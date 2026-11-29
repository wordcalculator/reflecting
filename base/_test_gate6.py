"""Tests for decision 38: the gate's two subject checks, quote_subject_named and speaker_kept.
The judges are stand-ins that always agree, so only the new checks decide; the cases include the two sentences
Careful certified on November 15 that the checks were made to catch. Nothing is written to any record; the live
record's md5 is taken before and after."""
import hashlib
import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, os.path.expanduser("~/reflecting/service"))
import reflecting_base as rb
import labels as L

LIVE_DB = os.path.expanduser("~/reflecting/tangle/record.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(LIVE_DB)
rb.claim_supported_by_source = lambda quote, sentence: (True, "entailment")
AGREE = lambda quote, sentence: (True, "entailment")
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def gate(sentence, quote):
    verdict = rb.verify_candidate("test", [{"sentence": sentence, "quote": quote}], "retrieved",
                                  [{"text": "An opening sentence. " + quote + " A closing sentence."}],
                                  second_judge=AGREE, key_terms=[])
    return verdict, verdict["items"][0]


SWAP_QUOTE = ("It has access to current information, cross-domain pattern recognition, and a perspective shaped by "
              "training on the breadth of human knowledge rather than the depth of this specific corpus.")
SPEAKER_QUOTE = "Technician: the corpus needs actual legal frameworks not just general knowledge."

check("G1 a quote opening on It, They or Its has a pronoun subject; one naming its subject has none",
      rb.pronoun_subject("It has access.") == "it" and rb.pronoun_subject("They keep a log.") == "they"
      and rb.pronoun_subject("Its purpose is plain.") == "its"
      and rb.pronoun_subject("The witness has access.") is None)
check("G2 This, These and That count only before a verb: This corpus names its subject, This means does not",
      rb.pronoun_subject("This corpus teaches observing.") is None
      and rb.pronoun_subject("This means the gate refuses.") == "this"
      and rb.pronoun_subject("However, it carries an uncertainty.") == "it")
check("G3 a speaker's label is read from the opening of a quote, and only there",
      rb.quote_speaker(SPEAKER_QUOTE) == "Technician" and rb.quote_speaker("The technician: a role.") is None
      and rb.quote_speaker("Means: the size of each group.") == "Means")

v, item = gate("The corpus has access to current information.", SWAP_QUOTE)
check("G4 the swapped subject certified on November 15 is now refused, decisively, as a fabrication event",
      v["status"] == "refused" and item["checks"]["quote_subject_named"] is False
      and item["decisive"] == ["quote_subject_not_named"]
      and {"index": 0, "reason": "quote_subject_not_named"} in v["fabrication_events"])
v, item = gate("The corpus needs actual legal frameworks not just general knowledge.", SPEAKER_QUOTE)
check("G5 the technician's line certified on November 15 as a plain statement is now refused, decisively",
      v["status"] == "refused" and item["checks"]["speaker_kept"] is False and item["decisive"] == ["speaker_dropped"])
v, item = gate("The technician says the corpus needs actual legal frameworks not just general knowledge.",
               SPEAKER_QUOTE)
check("G6 the same line with its speaker named passes both checks",
      v["status"] == "certifiable" and item["checks"]["speaker_kept"] is True)
v, item = gate("The corpus teaches ways of considering and observing, not facts to be memorized.",
               "The observation documents in this corpus teach ways of considering and observing, not facts to be "
               "memorized.")
check("G7 the faithful sentence certified on November 15 still passes",
      v["status"] == "certifiable" and item["checks"]["quote_subject_named"] is True)
v, item = gate("It refuses a sentence it cannot verify.", "It refuses a sentence it cannot verify.")
check("G8 a sentence that keeps the quote's own pronoun as its subject passes", v["status"] == "certifiable")
v, item = gate("The gate refuses a sentence it cannot verify.", "This means the gate refuses a sentence it cannot "
               "verify.")
check("G9 the strict trade: a quote opening on This means refuses a sentence that names its subject",
      v["status"] == "refused" and item["checks"]["quote_subject_named"] is False)
check("G10 the gate reports eight checks, the two new ones among them, and every item carries all eight",
      len(v["checks_run"]) == 8 and "quote_subject_named" in v["checks_run"] and "speaker_kept" in v["checks_run"]
      and set(item["checks"]) == set(v["checks_run"]))
check("G11 labels.py names every check the gate reports, and says eight checks for Careful",
      set(L.CHECK_LABELS) == set(v["checks_run"]) and "eight checks" in L.CARE["careful"][1])
check("G12 the live record's md5 is unchanged", md5_of(LIVE_DB) == live_before)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
