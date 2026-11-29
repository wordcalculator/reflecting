import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb

CRAFT = "White or blue mineral deposits at a joint indicate a slow leak at that fitting."
CORS_CLAIM = ("Enabling CORS on the Flask bridge is necessary for the browser to make requests to it, "
              "as otherwise the browser will block all requests.")
CORS_QUOTE = "RULE 3: ALWAYS enable CORS on the Flask app \u2014 without it the browser will block all requests."
ROBO_CLAIM = ("Lego Powered Up hubs can communicate with multiple devices simultaneously, "
              "allowing for complex interactions in a model.")
ROBO_QUOTE = "The SBC connects to the Lego hub over Bluetooth, sends timed motor commands, and the physical model moves."

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def run(claim, quote, judge=None):
    return rb.verify_candidate("t", [{"sentence": claim, "quote": quote}], "retrieved",
                               [{"text": quote}], second_judge=judge)


def raising_judge(quote, sentence):
    raise AssertionError("the second judge must not be called for a verbatim item")


# J1 the fabricated claim from the live run is refused by the second judge
v = run(ROBO_CLAIM, ROBO_QUOTE)
c = v["items"][0]["checks"]
print("   robotics checks:", c, "| second label:", v["items"][0]["second_judge_label"])
check("J1 fabricated robotics claim -> refused; first judge accepted, second judge refused",
      v["status"] == "refused" and c["quote_entails_sentence"] is True and c["second_judge_entails"] is False)

# J2 (changed Oct 26, S4 strict negation parity) the CORS paraphrase drops "without" -> refused, plain fail
v = run(CORS_CLAIM, CORS_QUOTE)
c = v["items"][0]["checks"]
check("J2 CORS paraphrase without->otherwise -> negation_parity False, refused, no negation fabrication event",
      v["status"] == "refused" and c["negation_parity"] is False
      and not any(e["reason"] == "negation_mismatch" for e in v["fabrication_events"]))

# J3 verbatim skips the second judge and says so
v = run(CRAFT, CRAFT)
check("J3a verbatim item -> certifiable", v["status"] == "certifiable")
check("J3b second judge label is 'verbatim'", v["items"][0]["second_judge_label"] == "verbatim")

# J4 (pair changed Oct 26 so negation parity passes) a judge that cannot run is a fail, never a pass
v = run(ROBO_CLAIM, ROBO_QUOTE, judge=lambda q, s: (None, None))
c = v["items"][0]["checks"]
check("J4 unavailable second judge -> item unscored, candidate refused",
      c["negation_parity"] is True and c["second_judge_entails"] is None
      and v["items"][0]["verdict"] == "unscored" and v["status"] == "refused")

# J5 a contradicting second judge is a decisive fail and a fabrication event
v = run(CORS_CLAIM, CORS_QUOTE, judge=lambda q, s: (False, "contradiction"))
check("J5 second judge contradiction -> decisive and recorded",
      "second_judge_contradicts" in v["items"][0]["decisive"]
      and any(e["reason"] == "second_judge_contradicts" for e in v["fabrication_events"]))

# J6 the judge is never called for verbatim items
v = run(CRAFT, CRAFT, judge=raising_judge)
check("J6 verbatim item never calls the second judge", v["status"] == "certifiable")

# J7 stoplist
v = run(ROBO_CLAIM, ROBO_QUOTE)
added = v["items"][0]["added_words"]
check("J7 added_words keeps content words and drops function words",
      "multiple" in added and "simultaneously" in added and "with" not in added)

# J8 splitter drops metadata and ALL-CAPS header lines
chunk = ("SUBJECT: Sequential Mode Timeout Risk\n"
         "BASIC PLUMBING \u2014 DRAIN WASTE VENT AND SUPPLY\n"
         "A slow leak often shows up as a damp patch on the ceiling below.\n")
sents = [s["text"] for s in rb.split_evidence_sentences([{"text": chunk}])]
print("   split:", sents)
check("J8 metadata line and ALL-CAPS header are dropped",
      sents == ["A slow leak often shows up as a damp patch on the ceiling below."])

# J9 the report shows the second-judge check
v = run(ROBO_CLAIM, ROBO_QUOTE)
report = rb.generate_approval_report("t", v)
check("J9 report shows second_judge_entails=False", "second_judge_entails=False" in report)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
