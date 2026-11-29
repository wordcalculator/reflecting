import contextlib
import glob
import hashlib
import io
import os
import random
import re
import sqlite3
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
import reflecting_base as rb
import reflecting_tangle as rt

LIVE_DB = os.path.expanduser("~/reflecting/tangle/record.db")
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_r3.db")
CORPUS = os.path.expanduser("~/reflecting/regression_corpus/*.txt")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(LIVE_DB)
if os.path.exists(SCRATCH):
    os.remove(SCRATCH)
rt.DB_PATH = SCRATCH
rt.init_db()
rb.log_constraint_prediction = lambda *a, **k: "stub_prediction"
rb.record_constraint_outcome = lambda *a, **k: None

DOCS = {}
for p in sorted(glob.glob(CORPUS)):
    with open(p, encoding="utf-8") as f:
        DOCS[os.path.basename(p)] = f.read()
MATERIAL = [{"text": t} for t in DOCS.values()]

ALL = []
for name, text in DOCS.items():
    for s in rb.split_evidence_sentences([{"text": text}]):
        ALL.append((name, s["text"]))
print("documents: %d | usable sentences: %d" % (len(DOCS), len(ALL)))

rng = random.Random(11)
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def gate(claim, quote):
    return rb.verify_candidate("t", [{"sentence": claim, "quote": quote}], "retrieved", MATERIAL)


def labels(v):
    it = v["items"][0]
    return "first=%s second=%s" % (it["entailment_label"], it["second_judge_label"])


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = fn(*a, **k)
    return out, buf.getvalue()


def count_rows():
    conn = sqlite3.connect(SCRATCH)
    n = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    conn.close()
    return n


def action_of(node_id):
    conn = sqlite3.connect(SCRATCH)
    row = conn.execute("SELECT action FROM nodes WHERE node_id = ?", (node_id,)).fetchone()
    conn.close()
    return row[0] if row else None


# T1 controls
sample = rng.sample(ALL, 10)
statuses = [gate(s, s)["status"] for _, s in sample]
print("T1:", statuses.count("certifiable"), "certifiable of", len(statuses))
check("T1 10 verbatim real sentences all certify", all(x == "certifiable" for x in statuses))


# T2 planted number
def bump_last_digit(s):
    ms = list(re.finditer(r"\d", s))
    if not ms:
        return None
    m = ms[-1]
    return s[:m.start()] + str((int(m.group()) + 1) % 10) + s[m.end():]


numeric = [(n, s) for n, s in ALL if re.search(r"\d", s)]
picks = rng.sample(numeric, min(12, len(numeric)))
bad = 0
for _, s in picks:
    v = gate(bump_last_digit(s), s)
    if not (v["status"] == "refused" and "number_not_in_quote" in v["items"][0]["decisive"]):
        bad += 1
        print("   NOT CAUGHT:", bump_last_digit(s))
print("T2: %d numeric sentences tested, %d not caught" % (len(picks), bad))
check("T2 every planted number is refused with number_not_in_quote", bad == 0 and len(picks) > 0)

# T3 inserted negation (measurement only)
NEG = [(" is ", " is not "), (" was ", " was not "), (" are ", " are not "),
       (" were ", " were not "), (" can ", " cannot ")]


def negate(s):
    for a, b in NEG:
        if a in s:
            return s.replace(a, b, 1)
    return None


negatable = [(n, s) for n, s in ALL if negate(s)]
picks = rng.sample(negatable, min(20, len(negatable)))
first = second = either = 0
for _, s in picks:
    v = gate(negate(s), s)
    c = v["items"][0]["checks"]
    first += c["quote_entails_sentence"] is False
    second += c["second_judge_entails"] is False
    refused_here = v["status"] != "certifiable"
    either += refused_here
    if not refused_here:
        print("   UNCAUGHT NEGATION (%s): %s" % (labels(v), negate(s)))
print("T3 (measurement, not asserted): %d negated sentences | first judge refused %d | second judge refused %d | gate refused %d"
      % (len(picks), first, second, either))

# T4a invented fabrications
FAKES = [
    "Immanuel Kant was born in Vienna and taught at the University of Vienna for forty years.",
    "History bleed was caused by a corrupted Qdrant index that duplicated every stored chunk.",
    "Feedback loops always stabilize a system and never amplify change.",
    "The minimal RAG package uses GPT-4 hosted in the cloud for all generation.",
    "The Reflector project abandoned its provenance layer after the first month.",
]
ok = 0
for f in FAKES:
    v = gate(f, f)
    hit = v["status"] == "refused" and "quote_not_found_in_material" in v["items"][0]["decisive"]
    ok += hit
    if not hit:
        print("   NOT REFUSED:", f, v["status"])
print("T4a: %d of %d invented statements refused" % (ok, len(FAKES)))
check("T4a all invented statements refused as quote_not_found_in_material", ok == len(FAKES))

# T4b real quote, wrong claim (claim and quote from different documents)
refused = 0
tested = 0
while tested < 15:
    (na, a), (nb, b) = rng.sample(ALL, 2)
    if na == nb:
        continue
    tested += 1
    v = gate(a, b)
    refused += v["status"] != "certifiable"
    if v["status"] == "certifiable":
        print("   CERTIFIED MISMATCH (%s): %s <- %s" % (labels(v), a, b))
print("T4b: %d of %d mismatched pairs refused" % (refused, tested))
check("T4b all mismatched claim/quote pairs refused", refused == tested)

# T5 toy sentence
v = rb.verify_candidate("t", [{"sentence": "The sky is blue.", "quote": ""}], "retrieved", MATERIAL)
check("T5 toy sentence -> insufficient_checks", v["status"] == "insufficient_checks")

# T6 end to end with real Mistral
chunk = [{"text": DOCS["feedback_loops.txt"]}]
d = rb.draft_items("feedback loops", chunk, max_claims=4)
print("T6 draft mode:", d["mode"], "| origin:", d["origin"], "| items:", len(d["items"]))
for it in d["items"]:
    print("   -", it["sentence"])
n0 = count_rows()
r, _ = quiet(rb.request_human_approval, "feedback loops", None, retrieved_content=chunk,
             items=d["items"], origin=d["origin"], input_fn=lambda p: "yes")
check("T6a assembled draft reaches the gate and certifies; one node", r["status"] == "certified" and count_rows() == n0 + 1)
check("T6b verify_node true for the certified node", rt.verify_node(r["node_id"]) is True)

# T7 History document, narrative path, real narrative checks
text = DOCS["reflector_project_history.txt"]
n0 = count_rows()
r, shown = quiet(rb.request_human_approval, "Reflector project history", text,
                 origin="narrative", input_fn=lambda p: "yes")
v = r.get("detail", {})
for name, a in v.get("advisory", {}).items():
    print("   narrative %s: %s score=%s %s" % (name, a["state"], a["score"], a["note"]))
check("T7a History document -> attested_narrative", r["status"] == "attested_narrative" and count_rows() == n0 + 1)
check("T7b node action is attested_narrative", action_of(r["node_id"]) == "attested_narrative")
check("T7c report says advisory and lists checks not run",
      "advisory" in shown.lower() and "Checks NOT run:" in shown)

check("S the live record's md5 unchanged", md5_of(LIVE_DB) == live_before)

failed = [n for n, ok_ in results if not ok_]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
