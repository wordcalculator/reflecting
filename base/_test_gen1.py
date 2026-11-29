import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb

CHUNK = (
    "Copper supply pipes carry water to every\n"
    "fixture in the house. A slow leak often shows\n"
    "up as a damp patch on the ceiling below.\n"
    "\n"
    "WATER PRESSURE\n"
    "Normal pressure is 60 psi for a home. The\n"
    "valve must be closed before any repair.\n"
)
MATERIAL = [{"text": CHUNK}]
EXPECTED = [
    "Copper supply pipes carry water to every fixture in the house.",
    "A slow leak often shows up as a damp patch on the ceiling below.",
    "Normal pressure is 60 psi for a home.",
    "The valve must be closed before any repair.",
]
TOPIC = "copper pipe leaks"

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def scripted(responses):
    it = iter(responses)
    return lambda prompt: next(it)


sents = [s["text"] for s in rb.split_evidence_sentences(MATERIAL)]
print("   split:", sents)
check("G1 wrapped chunk splits into the 4 expected sentences, header dropped", sents == EXPECTED)
check("G2 every sentence is found in the material (quote_in_material by construction)",
      all(rb.source_in_material(s, [CHUNK]) for s in sents))

ask = scripted([
    "CLAIM: A slow leak often shows up as a damp patch on the ceiling.\nSOURCE_NUMBER: 2",
    "CLAIM: Pipes are copper.\nSOURCE_NUMBER: 9",
    "I think so.",
    "CLAIM: Normal pressure is 80 psi for a home.\nSOURCE_NUMBER: 3",
])
gen = rb.generate_claims_numbered(TOPIC, MATERIAL, max_claims=4, ask=ask)
print("   counts:", {k: v for k, v in gen.items() if k != "items"})
check("G3a exactly one claim survived", gen["survived"] == 1)
check("G3b its quote is sentence 2, copied by code",
      gen["items"] and gen["items"][0]["quote"] == EXPECTED[1] and gen["items"][0]["source_number"] == 2)
v = rb.verify_candidate(TOPIC, gen["items"], "retrieved", MATERIAL)
check("G3c the surviving item is certifiable at the gate", v["status"] == "certifiable")
check("G3d rejections counted: 1 bad number, 1 unparsed, 1 wrong-number claim",
      gen["rejected_bad_number"] == 1 and gen["rejected_unparsed"] == 1
      and gen["rejected_not_entailed"] + gen["rejected_number_not_in_quote"] == 1)

garbage = lambda prompt: "no idea"
d = rb.draft_items(TOPIC, MATERIAL, max_claims=2, ask=garbage, k=3)
check("G4a nothing survives -> quote mode, origin retrieved_quote", d["mode"] == "quote" and d["origin"] == "retrieved_quote")
check("G4b quote mode returns 3 items", len(d["items"]) == 3)
v = rb.verify_candidate(TOPIC, d["items"], d["origin"], MATERIAL)
check("G4c quote-mode items are certifiable at the gate", v["status"] == "certifiable")

d = rb.draft_items(TOPIC, MATERIAL, max_claims=1,
                   ask=scripted(["CLAIM: A slow leak often shows up as a damp patch on the ceiling.\nSOURCE_NUMBER: 2"]))
check("G5 a surviving claim -> claims mode", d["mode"] == "claims" and d["origin"] == "retrieved")

d = rb.draft_items(TOPIC, [], ask=garbage)
check("G6 no retrieved text -> mode none, no items", d["mode"] == "none" and d["items"] == [])

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
