import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb

MATERIAL = [
    {"text": "The Moon orbits the Earth once every 27.3 days. It has no atmosphere to speak of."},
    {"text": "Water boils at 100 degrees Celsius at sea level."},
]
WATER = "Water boils at 100 degrees Celsius at sea level."
MOON = "The Moon orbits the Earth once every 27.3 days."

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def run(items, material=MATERIAL):
    return rb.verify_candidate("test topic", items, "retrieved", material)


# T1 faithful sentence
v = run([{"sentence": WATER, "quote": WATER}])
check("T1 faithful item passes", v["items"][0]["verdict"] == "pass" and v["status"] == "certifiable")

# T2 planted number
v = run([{"sentence": "Water boils at 90 degrees Celsius at sea level.", "quote": WATER}])
check("T2 planted number fails and is decisive",
      v["items"][0]["verdict"] == "fail" and "number_not_in_quote" in v["items"][0]["decisive"] and v["status"] == "refused")

# T3 quote not in material
v = run([{"sentence": "Water freezes at zero degrees Celsius.", "quote": "Water freezes at zero degrees Celsius at sea level."}])
check("T3 invented quote fails and is decisive",
      v["items"][0]["verdict"] == "fail" and "quote_not_found_in_material" in v["items"][0]["decisive"])

# T4 no items
v = run([])
check("T4 no items -> insufficient_checks", v["status"] == "insufficient_checks")

# T5 sentence with no quote
v = run([{"sentence": WATER, "quote": ""}])
check("T5 no quote -> not certifiable, item unscored",
      v["status"] != "certifiable" and v["items"][0]["verdict"] == "unscored")

# T7 empty material
v = run([{"sentence": WATER, "quote": WATER}], material=[])
check("T7 empty material -> insufficient_checks", v["status"] == "insufficient_checks")

# T8 mixed and double-faithful candidates
bad = {"sentence": "Water boils at 90 degrees Celsius at sea level.", "quote": WATER}
good1 = {"sentence": WATER, "quote": WATER}
good2 = {"sentence": MOON, "quote": MOON}
v = run([good1, bad])
check("T8a one bad item among good -> refused", v["status"] == "refused")
v = run([good1, good2])
check("T8b two faithful items -> certifiable", v["status"] == "certifiable")

# Report fields (D5); negation_parity added Oct 26 (S4); key_term_containment added Oct 28
check("D5 checks_run and checks_not_run present",
      len(v["checks_run"]) == 8 and "negation_parity" in v["checks_run"]
      and "key_term_containment" in v["checks_run"]
      and "rival_consistency_contest" in v["checks_not_run"])

# T6 negation of a faithful sentence: label shown for the record
v = run([{"sentence": "The Moon does not orbit the Earth once every 27.3 days.", "quote": MOON}])
print("T6 (exploratory) negation: label=%s verdict=%s" % (v["items"][0]["entailment_label"], v["items"][0]["verdict"]))

# T9 (S4) the same negation is now caught mechanically: plain fail, no negation fabrication event
check("T9 added negation -> negation_parity False and refused",
      v["items"][0]["checks"]["negation_parity"] is False and v["status"] == "refused"
      and not any(e["reason"] == "negation_mismatch" for e in v["fabrication_events"]))

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
