"""Tests for service/core.py with the real gate and a scratch record of its own.
Search and drafting are stand-ins in the same shape as interface/_test_ui.py, so no model drafts
and Qdrant is not searched. The live record's fingerprint is taken before and after: it must not change."""
import hashlib
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core
import settings as S

rb, rt, pr = core.rb, core.rt, core.pr
SCRATCH = os.path.expanduser("~/reflecting/tangle/_scratch_servicetest.db")
TEST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_servicetest_log.db")
GIST_LOG = os.path.expanduser("~/reflecting/tangle/_scratch_servicetest_gistlog.db")


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


live_before = md5_of(S.LIVE_DB)
for path in (SCRATCH, TEST_LOG, GIST_LOG):
    if os.path.exists(path):
        os.remove(path)

TEXT = ("Copper is a ductile metal with very high electrical conductivity, second only to "
        "silver among pure metals. Pure copper melts at about 1085 degrees Celsius.")
S2 = "Pure copper melts at about 1085 degrees Celsius."
GOOD = [{"sentence": S2, "quote": S2}]
BAD = [{"sentence": "Pure copper melts at about 1450 degrees Celsius.", "quote": S2}]
TEXT2 = "Silver is the best electrical conductor of all the pure metals at room temperature."
MIXED = [{"sentence": S2, "quote": S2}, {"sentence": TEXT2, "quote": TEXT2}]

state = {"items": GOOD, "trust": "reviewed", "mixed": False}


def fake_retrieve(question, k=5, terms=None, collection=None, group=None):
    content = [{"text": TEXT, "score": 0.6, "found_by": ["meaning"],
                "metadata": {"chunk_id": "copper#melting" if state["trust"] == "reviewed" else "copper#unvetted",
                              "trust": state["trust"], "group": group}}]
    if state["mixed"]:
        content.append({"text": TEXT2, "score": 0.5, "found_by": ["meaning"],
                        "metadata": {"chunk_id": "silver#conductivity", "trust": "pending_review", "group": group}})
    return {"terms": [], "content": content}


def fake_draft_items(topic, chunks, max_claims=4, ask=None, k=3):
    return {"mode": "claims", "origin": "retrieved", "items": state["items"], "generation": {}}


pr.retrieve_pilot = fake_retrieve
rb.draft_items = fake_draft_items

results = []


def check(name, condition):
    results.append(bool(condition))
    print(("PASS " if condition else "FAIL ") + name)


def refused(name, fn):
    """True when fn is refused with exactly the named refusal."""
    try:
        fn()
    except core.Refusal as e:
        return e.name == name
    return False


def rows():
    conn = sqlite3.connect(SCRATCH)
    n = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    conn.close()
    return n


def answer(items, trust="reviewed", mixed=False):
    state.update(items=items, trust=trust, mixed=mixed)
    return svc.ask("How hot does copper melt?", "Drafts")


# Opening.
try:
    core.open_service(S.LIVE_DB, "scratch")
    check("S01 the live record is refused in scratch mode", False)
except ValueError as e:
    check("S01 the live record is refused in scratch mode", "refusing" in str(e))
svc = core.open_service(SCRATCH, "scratch", TEST_LOG)
check("S02 the record path follows the service", rt.DB_PATH == SCRATCH and svc.info()["mode"] == "scratch")
# Decision 33: standing is read from vouch nodes in the chain. The stand-in sections, and those a person vouches for.
KNOWN = ["copper#melting", "copper#unvetted", "shared#one", "glossary#steering", "describe#method", "doc#whole"]
pr.load_chunks = lambda collection: ([{"text": "", "metadata": {"chunk_id": cid}} for cid in KNOWN]
                                     if collection == "pilot_drafts" else [])
for cid in ("copper#melting", "shared#one", "glossary#steering"):
    svc.vouch(cid, "vouched for these tests")

# Questions and scope.
check("S03 empty question refused", refused("empty_question", lambda: svc.explore("   ", "Drafts")))
check("S04 question over 500 characters refused", refused("question_too_long", lambda: svc.start_ask("x" * 501, "Drafts")))
check("S05 unknown stage refused", refused("unknown_stage", lambda: svc.explore("copper", "Nowhere")))
check("S06 group on Reference refused", refused("group_needs_drafts", lambda: svc.explore("copper", "Reference", "Foundation")))
check("S07 web refused while switched off", refused("web_disabled", lambda: svc.start_ask("copper", "Drafts", web=True)))

# A faithful sentence from a reviewed source: certifiable, approvable, written once.
a = answer(GOOD)
items = [it["index"] for it in a["verdict"]["items"]]
check("S08 faithful sentence is certifiable", a["state"] == "ready" and a["verdict"]["status"] == "certifiable")
check("S09 every sentence approvable", a["approvable_items"] == items and a["can_approve"])
before = rows()
r = svc.approve(a["answer_id"])
check("S10 approve writes one record", r["status"] == "certified" and rows() == before + 1)
check("S11 the new record's hash checks out", svc.verify_record(r["node_id"]) is True)
check("S12 a decided answer cannot be approved again", refused("not_waiting", lambda: svc.approve(a["answer_id"])))

# A planted number: the gate refuses, and so does approval.
a = answer(BAD)
before = rows()
check("S13 planted number refused by the gate", a["verdict"]["status"] != "certifiable" and a["approvable_items"] == [])
check("S14 approval of a refused sentence refused", refused("gate_refused", lambda: svc.approve(a["answer_id"])))
check("S15 nothing written, answer still waiting", rows() == before and svc.get_answer(a["answer_id"])["state"] == "ready")

# A faithful sentence from an unvetted source: passes the gate, but cannot be approved.
a = answer(GOOD, trust="pending_review")
check("S16 uncleared source: nothing approvable", a["approvable_items"] == [])
check("S17 approval refused for the uncleared source", refused("source_not_cleared", lambda: svc.approve(a["answer_id"])))
check("S18 reject leaves nothing written", svc.reject(a["answer_id"])["status"] == "rejected" and rows() == before)

# Mixed sources: only the sentence from the reviewed source can be approved.
a = answer(MIXED, mixed=True)
first, second = [it["index"] for it in a["verdict"]["items"]]
check("S19 mixed: only the reviewed sentence approvable", a["approvable_items"] == [first])
check("S20 mixed: the draft-source sentence refused", refused("source_not_cleared", lambda: svc.approve(a["answer_id"], [second])))
check("S21 mixed: an unknown sentence number refused", refused("unknown_sentence", lambda: svc.approve(a["answer_id"], [99])))
before = rows()
r = svc.approve(a["answer_id"], [first])
check("S22 mixed: approving the reviewed sentence writes one record", r["status"] == "certified" and rows() == before + 1)

# One question at a time.
held = svc.start_ask("How hot does copper melt?", "Drafts")
check("S23 a second question while one is working is busy", refused("busy", lambda: svc.start_ask("copper", "Drafts")))
svc.finish_ask(held)
check("S24 the slot frees once the work ends", svc.ask("How hot does copper melt?", "Drafts")["state"] == "ready")

# Reading the record.
recs = svc.read_records()
check("S25 records read back, all intact", len(recs) == rows() and all(x["verified"] for x in recs))
check("S26 unknown record refused", refused("unknown_record", lambda: svc.verify_record("no-such-node")))

# The drafting model comes from settings.py.
check("S28 the service applies the drafting model from settings", rb.DRAFT_MODEL == S.DRAFT_MODEL
      and svc.info()["draft_model"] == S.DRAFT_MODEL)
chosen = S.DRAFT_MODEL
S.DRAFT_MODEL = "a-different-model"
other = core.open_service(SCRATCH, "scratch", TEST_LOG)
check("S29 a change in settings changes the drafting model", rb.DRAFT_MODEL == "a-different-model"
      and other.info()["draft_model"] == "a-different-model")
S.DRAFT_MODEL = chosen
core.open_service(SCRATCH, "scratch", TEST_LOG)

# Every stage at once. Stand-ins that answer differently for each collection, and remember which were searched.
searched = []


def staged_retrieve(question, k=5, terms=None, collection=None, group=None):
    searched.append(collection)
    if collection == "pilot_drafts":
        content = [{"text": TEXT, "score": 0.6, "found_by": ["meaning"],
                    "metadata": {"chunk_id": "shared#one", "trust": "reviewed", "group": group}},
                   {"text": "draft keyword", "score": None, "found_by": ["keyword:a", "keyword:b"],
                    "metadata": {"chunk_id": "drafts#kw", "trust": "claude_draft", "group": group}}]
        content += [{"text": "draft %d" % i, "score": 0.2 + i / 100, "found_by": ["meaning"],
                     "metadata": {"chunk_id": "drafts#%d" % i, "trust": "claude_draft", "group": group}} for i in range(4)]
        return {"terms": ["a", "b"], "content": content}
    content = [{"text": "reference best", "score": 0.7, "found_by": ["meaning"],
                "metadata": {"chunk_id": "ref#best", "trust": "pending_review"}},
               {"text": TEXT, "score": 0.5, "found_by": ["meaning"],
                "metadata": {"chunk_id": "shared#one", "trust": "pending_review"}}]
    content += [{"text": "reference %d" % i, "score": 0.1 + i / 100, "found_by": ["meaning"],
                 "metadata": {"chunk_id": "ref#%d" % i, "trust": "pending_review"}} for i in range(3)]
    return {"terms": ["b", "c"], "content": content}


pr.retrieve_pilot = staged_retrieve
e = svc.explore("copper", None)
stages_seen = {s["stage"] for s in e["sections"]}
check("S30 no stage: Drafts and Reference searched, never History, each section says its stage", stages_seen == {"Drafts", "Reference"}
      and sorted(searched) == ["pilot_drafts", "pilot_reference"])
check("S31 meaning results merged by score, best first", e["sections"][0]["chunk_id"] == "ref#best")
check("S32 meaning results capped at the same number as one stage", e["by_meaning"] == S.MEANING_RESULTS)
check("S33 a section in both stages is kept for each, not overwritten",
      sorted(s["stage"] for s in e["sections"] if s["chunk_id"] == "shared#one") == ["Drafts", "Reference"])
check("S34 each stage's keywords kept once each", e["terms"] == ["a", "b", "c"])
searched.clear()
e = svc.explore("copper", None, "Foundation")
check("S35 a topic searches Drafts alone", searched == ["pilot_drafts"] and {s["stage"] for s in e["sections"]} == {"Drafts"})
searched.clear()
state.update(items=GOOD, trust="reviewed", mixed=False)
a = svc.ask("How hot does copper melt?")
check("S36 ask with no stage searches every stage and is checked as usual",
      sorted(searched) == ["pilot_drafts", "pilot_reference"] and a["state"] == "ready" and a["verdict"] is not None)
searched.clear()
e = svc.explore("copper", "History")
check("S59 History, when chosen, is searched alone and each section says so",
      searched == ["pilot_history"] and {s["stage"] for s in e["sections"]} == {"History"})
check("S60 every stage at once is Drafts and Reference; History is a stage of its own",
      S.ALL_AT_ONCE_STAGES == ["Drafts", "Reference"] and S.STAGES.get("History") == "pilot_history"
      and svc.info()["all_at_once_stages"] == ["Drafts", "Reference"])
check("S61 a topic on History is refused, because topics belong to Drafts",
      refused("group_needs_drafts", lambda: svc.explore("copper", "History", "Foundation")))
pr.retrieve_pilot = fake_retrieve

# Careful: the checks run, but nothing can be approved.
state.update(items=GOOD, trust="reviewed", mixed=False)
a = svc.ask("How hot does copper melt?", care="careful")
check("S37 careful runs the checks", a["care"] == "careful" and a["verdict"] is not None
      and a["verdict"]["status"] == "certifiable")
check("S38 careful: nothing approvable, even when the gate passed and the source is cleared",
      a["approvable_items"] == [] and not a["can_approve"])
before = rows()
check("S39 approving a careful answer is refused, and nothing is written",
      refused("not_for_the_record", lambda: svc.approve(a["answer_id"])) and rows() == before)
check("S40 a careful answer can still be set aside", svc.reject(a["answer_id"])["status"] == "rejected")


def raises_value_error(fn):
    """True when fn stops with a plain error, as setup mistakes and not-yet-built levels do."""
    try:
        fn()
    except ValueError:
        return True
    return False


check("S41 an unknown care level is refused",
      raises_value_error(lambda: svc.start_ask("copper", care="sloppy")))

# The conversation log.
try:
    core.open_service(SCRATCH, "scratch", S.LIVE_LOG)
    check("S42 the live conversation log is refused in scratch mode", False)
except ValueError as e:
    check("S42 the live conversation log is refused in scratch mode", "refusing" in str(e))
turns_before = svc.verify_log()["turns"]
state.update(items=GOOD, trust="reviewed", mixed=False)
a = svc.ask("How hot does copper melt?", care="careful")
check("S43 a finished answer writes one turn and says which", svc.verify_log()["turns"] == turns_before + 1
      and a["conversation_id"] and a["turn_id"] and a["log_error"] is None)
turn = svc.read_conversation(a["conversation_id"])[-1]["record"]
check("S44 the turn keeps the question, care, sources and outcome",
      turn["question"] == "How hot does copper melt?" and turn["care"] == "careful"
      and turn["sources"] and all(s["trust"] == "reviewed" for s in turn["sources"])
      and turn["outcome"]["status"] == "certifiable" and turn["outcome"]["refused"] == [])
b = svc.ask("And what about silver?", care="careful", conversation_id=a["conversation_id"])
mine = [h for h in svc.history() if h["conversation_id"] == a["conversation_id"]]
check("S45 a second question joins the same conversation", b["conversation_id"] == a["conversation_id"]
      and mine and mine[0]["questions"] == 2 and svc.history()[0]["conversation_id"] == a["conversation_id"])
check("S46 an unknown conversation is refused before the working slot is taken",
      refused("unknown_conversation", lambda: svc.start_ask("copper", conversation_id="c-nope"))
      and svc.ask("How hot does copper melt?")["state"] == "ready")
check("S47 reading an unknown conversation is refused",
      refused("unknown_conversation", lambda: svc.read_conversation("c-nope")))
r_before, t_before = rows(), svc.verify_log()["turns"]
c = svc.ask("How hot does copper melt?")
svc.approve(c["answer_id"])
check("S48 approval writes the record, not the log; the log already holds the answer",
      rows() == r_before + 1 and svc.verify_log()["turns"] == t_before + 1)
check("S49 the conversation log is intact", svc.verify_log()["intact"])
check("S50 the record and the log are separate files", os.path.realpath(svc.log_path) != os.path.realpath(SCRATCH))

# Talk (decision 30). The model is a stand-in that remembers what it was asked.
asked = []


def fake_ollama(prompt, num_predict=200):
    asked.append(prompt)
    if "fail the model" in prompt:
        raise RuntimeError("the drafting model could not be reached")
    return "A plain answer from the stand-in model."


def talk_retrieve(question, k=5, terms=None, collection=None, group=None):
    if collection != "pilot_drafts":
        return {"terms": [], "content": []}
    content = [{"text": "GLOSSARY: a repulsor is a forbidden state.", "score": None, "found_by": ["keyword:repulsor"],
                "metadata": {"chunk_id": "glossary#steering", "trust": "reviewed"}},
               {"text": "ORDINARY: a story about the colour blue.", "score": None, "found_by": ["keyword:blue"],
                "metadata": {"chunk_id": "story#blue", "trust": "claude_draft"}}]
    score = 0.45 if "observe" in question else 0.20
    content.append({"text": "MEANING: describe before interpreting.", "score": score, "found_by": ["meaning"],
                    "metadata": {"chunk_id": "describe#method", "trust": "claude_draft"}})
    if "repulsor" not in question:
        content = content[1:]
    return {"terms": [], "content": content}


real_ollama = rb._ollama_ask
rb._ollama_ask = fake_ollama
pr.retrieve_pilot = talk_retrieve
r_before = rows()
t = svc.ask("What is a repulsor?", care="talk")
check("S51 talk is accepted: a plain answer, no checks", t["state"] == "ready" and t["care"] == "talk"
      and t["verdict"] is None and t["text"] == "A plain answer from the stand-in model.")
check("S52 a defined-term hit counts as covered even when the meaning score is low, which is left out",
      t["covered"] is True and "GLOSSARY" in asked[-1] and "MEANING" not in asked[-1])
check("S53 an ordinary-word hit is never given to Talk", "ORDINARY" not in asked[-1])
o = svc.ask("How do I observe without concluding?", care="talk")
check("S54 a strong meaning result alone counts as covered", o["covered"] is True and "MEANING" in asked[-1])
h = svc.ask("What is a blue heron?", care="talk")
check("S55 not covered: no corpus material, and code opens the answer itself",
      h["covered"] is False and "MEANING" not in asked[-1] and "ORDINARY" not in asked[-1]
      and h["text"].startswith(core.L.NOT_COVERED_OPENING))
check("S56 a talk answer can never be approved, and nothing is written",
      t["approvable_items"] == [] and refused("not_for_the_record", lambda: svc.approve(t["answer_id"]))
      and rows() == r_before)
logged = svc.read_conversation(h["conversation_id"])[-1]["record"]
check("S57 a talk turn is logged with its care, coverage and answer",
      logged["care"] == "talk" and logged["covered"] is False and logged["answer"] == [h["text"]])
f = svc.ask("fail the model please", care="talk")
check("S58 a model failure becomes the answer's error, and the working slot is freed",
      f["state"] == "error" and "could not be reached" in f["error"]
      and svc.ask("What is a repulsor?", care="talk")["state"] == "ready")

# Familiarity (decision 32): one line shared with Talk.
check("S62 the dial: high from FAMILIAR_SCORE, middle from Talk's line or a defined-term hit, low otherwise",
      t["familiarity"] == "middle" and o["familiarity"] == "high" and h["familiarity"] == "low")
like_r10 = [{"text": "everyday wording", "score": 0.2996, "found_by": ["meaning"], "metadata": {}}]
weaker = [dict(like_r10[0], score=0.21)]
check("S63 a best score of 0.2996, like R10, is covered and middle; at 0.21 it is neither",
      core.talk_material(like_r10, [])[1] is True and core.familiarity(like_r10, []) == "middle"
      and core.talk_material(weaker, [])[1] is False and core.familiarity(weaker, []) == "low")
e = svc.explore("How do I observe without concluding?")
r = svc.ask("How do I observe without concluding?", care="careful")
check("S64 explore and the careful and record levels report the dial too, and the log keeps it",
      e["familiarity"] == "high" and r["familiarity"] == "high"
      and svc.read_conversation(r["conversation_id"])[-1]["record"]["familiarity"] == "high"
      and svc.read_conversation(h["conversation_id"])[-1]["record"]["familiarity"] == "low")

# Source trust and the lights (decision 33).
check("S65 standing: vouched only by a vouch in the chain, never by a label alone; working ground for a baseline draft "
      "in Drafts; drafted in History or Reference",
      core.standing({"chunk_id": "copper#melting", "trust": "reviewed"}) == "vouched"
      and core.standing({"chunk_id": "x#label-only", "trust": "reviewed", "stage": "Reference"}) == "drafted"
      and core.standing({"trust": "claude_draft", "stage": "Drafts"}) == "working_ground"
      and core.standing({"trust": "claude_draft"}, "History") == "drafted"
      and core.standing({"trust": "pending_review", "stage": "Reference"}) == "drafted")
sec = lambda trust, stage: {"metadata": {"trust": trust, "stage": stage,
                                         "chunk_id": "copper#melting" if trust == "reviewed" else None}}
v, w, d = sec("reviewed", "Drafts"), sec("claude_draft", "Drafts"), sec("pending_review", "Reference")
check("S66 the dial: none, working ground, then low, middle and high by the share of vouched sections, in thirds",
      core.source_trust([]) == ("none", 0.0) and core.source_trust([d]) == ("none", 0.0)
      and core.source_trust([w, d]) == ("working_ground", 0.0) and core.source_trust([v, w, d, d])[0] == "low"
      and core.source_trust([v, w, d]) == ("middle", 0.333) and core.source_trust([v, v, w]) == ("high", 0.667))
check("S67 Talk answers read the sections they were given",
      t["source_trust"] == "high" and t["vouched_share"] == 1.0 and o["source_trust"] == "working_ground"
      and h["source_trust"] == "none")
check("S68 the lights: outside the corpus and nothing vetted only when true; a refused sentence lights check failed",
      h["lights"]["outside_corpus"] and h["lights"]["nothing_vetted"] and not t["lights"]["outside_corpus"]
      and not t["lights"]["nothing_vetted"] and o["lights"]["nothing_vetted"] and not o["lights"]["outside_corpus"]
      and not h["lights"]["web_used"]
      and core.lights("high", 1.0, {"items": [{"verdict": "pass"}, {"verdict": "fail"}]})["check_failed"]
      and not core.lights("high", 1.0, {"items": [{"verdict": "pass"}]})["check_failed"])
e = svc.explore("How do I observe without concluding?")
check("S69 explore and the careful level carry the dial and lights, and the log keeps the dial",
      e["source_trust"] == "working_ground" and e["lights"]["nothing_vetted"] and r["source_trust"] == "working_ground"
      and svc.read_conversation(r["conversation_id"])[-1]["record"]["source_trust"] == "working_ground")

# The dial counts only what an answer can rest on (decision 33, the fix found live on November 8).
def offcorpus_retrieve(question, k=5, terms=None, collection=None, group=None):
    if collection != "pilot_drafts":
        return {"terms": [], "content": []}
    content = [{"text": "a weak, reviewed glossary entry", "score": 0.15, "found_by": ["meaning"],
                "metadata": {"chunk_id": "glossary#weak", "trust": "reviewed"}},
               {"text": "an ordinary-word hit on a reviewed section", "score": None, "found_by": ["keyword:notes"],
                "metadata": {"chunk_id": "glossary#notes", "trust": "reviewed"}}]
    if "permission" in question:
        content += [{"text": "ethics %d" % i, "score": 0.30 - i / 100, "found_by": ["meaning"],
                     "metadata": {"chunk_id": "ethics#%d" % i, "trust": "claude_draft"}} for i in range(3)]
    return {"terms": [], "content": content}


pr.retrieve_pilot = offcorpus_retrieve
world = svc.explore("Who won the 1998 World Cup?")
world_r = svc.ask("Who won the 1998 World Cup?", care="careful")
check("S70 an off-corpus question reads none, with both lights lit, even when weak reviewed sections were shown",
      world["source_trust"] == "none" and world["lights"]["nothing_vetted"] and world["lights"]["outside_corpus"]
      and world_r["source_trust"] == "none" and world_r["lights"]["nothing_vetted"])
notes = svc.explore("Do I need permission before I keep notes about a person?")
check("S71 a question resting on baseline drafts reads working ground; the ordinary-word hit is not counted",
      notes["source_trust"] == "working_ground" and notes["vouched_share"] == 0.0 and notes["familiarity"] == "middle")
rb._ollama_ask = real_ollama
pr.retrieve_pilot = fake_retrieve

# The standing ladder in code (decision 33).
check("S72 a vouch needs a reason, a known section and a check-again-by date after today",
      refused("vouch_needs_reason", lambda: svc.vouch("doc#whole", "  "))
      and refused("unknown_section", lambda: svc.vouch("nope#nope", "a reason"))
      and refused("bad_check_date", lambda: svc.vouch("doc#whole", "a reason", check_again_by="2020-01-01"))
      and refused("bad_check_date", lambda: svc.vouch("doc#whole", "a reason", check_again_by="soon")))
vch = svc.vouch("copper#unvetted", "checked against a handbook", check_again_by="2099-01-01")
node = rt.get_node(vch["node_id"])
check("S73 a vouch is a node in the chain with the voucher's name, the rules version and the check-again-by date",
      node["action"] == "vouch" and node["member"] == S.VOUCHER and node["payload"]["voucher"] == S.VOUCHER
      and node["payload"]["rules_version"] == S.RULES_VERSION and node["payload"]["check_again_by"] == "2099-01-01"
      and "copper#unvetted" in svc.vouches()["vouched"] and rt.verify_chain()["intact"])
a = answer(GOOD, trust="pending_review")
check("S74 once vouched, a sentence from that section can be approved", a["approvable_items"] != [])
svc.reject(a["answer_id"])
svc.withdraw_vouch("copper#unvetted", "the handbook was out of date")
a = answer(GOOD, trust="pending_review")
check("S75 a withdrawn vouch no longer counts; withdrawing it again is refused",
      a["approvable_items"] == [] and refused("not_vouched", lambda: svc.withdraw_vouch("copper#unvetted", "again")))
svc.reject(a["answer_id"])
rt.write_node("standing_doc#whole", S.VOUCHER, "vouch", "a vouch whose date has passed",
              {"target": "doc#whole", "voucher": S.VOUCHER, "rules_version": S.RULES_VERSION, "reason": "test",
               "check_again_by": "2020-01-01"}, "standing")
check("S76 a vouch past its check-again-by date lapses and is listed as due",
      "doc#whole" in svc.vouches()["due"] and "doc#whole" not in svc.vouches()["vouched"]
      and core.standing({"stable_id": "doc#whole", "trust": "reviewed"}) == "drafted")
wg = {"items": [{"index": 1, "verdict": "pass", "source_index": 0, "quote": S2, "sentence": S2}]}
wchunks = [{"text": S2, "metadata": {"chunk_id": "drafts#wg", "trust": "claude_draft", "stage": "Drafts"}}]
check("S77 working ground is approvable in the scratch record only",
      core.apply_trust(wg, wchunks, "q", "scratch")[0]["trust_ok"] is True
      and core.apply_trust(wg, wchunks, "q", "live")[0]["trust_ok"] is False
      and core.apply_trust(wg, wchunks, "q", "scratch")[0]["standing"] == "working_ground")
a = answer(GOOD)
r = svc.approve(a["answer_id"])
cert = rt.get_node(r["node_id"])
check("S78 an approval records the voucher's name and the standing of each source it rests on",
      cert["member"] == S.VOUCHER and cert["payload"]["verdict"]["sources"][0]["standing"] == "vouched"
      and cert["payload"]["verdict"]["mode"] == "scratch")

# The gist (decisions 26, 27, 29, 35 and 37), on a log of its own and on the test's log, which by now holds history.
L, G = core.L, core.G
rb._ollama_ask = fake_ollama
pr.retrieve_pilot = talk_retrieve
fresh = core.open_service(SCRATCH, "scratch", GIST_LOG)
x = fresh.ask("What is a blue heron?", care="talk")
check("S79 with no history the gist says only that nothing bears on the question yet, and the model is told so",
      x["gist"]["sentences"] == [L.GIST_NOTHING_YET] and L.GIST_NOTHING_YET in asked[-1]
      and x["gist_heading"] == L.GIST_HEADING)
check("S80 the gist is never part of the answer's text",
      L.GIST_NOTHING_YET not in x["text"] and x["text"].startswith(L.NOT_COVERED_OPENING))
logged = fresh.read_conversation(x["conversation_id"])[-1]["record"]
check("S81 the log keeps the gist only as commentary",
      logged.get("gist_commentary") == G.as_text(x["gist"]) and "gist" not in logged)
y = fresh.ask("What is a repulsor?", care="talk", conversation_id=x["conversation_id"])
here = L.GIST_ASKED_HERE % "What is a blue heron?"
check("S82 an earlier question of the conversation is in the gist and in what the model was told",
      here in y["gist"]["sentences"] and here in asked[-1])
fresh.log.append(x["conversation_id"], {"question": "seeded", "care": "talk", "state": "ready",
                                       "sources": [], "gist": "MARKER-NEVER-READ"})
z = fresh.ask("What is a repulsor?", care="talk", conversation_id=x["conversation_id"])
check("S83 a turn's gist commentary is never read into a later gist",
      "MARKER-NEVER-READ" not in str(z["gist"]) and "MARKER-NEVER-READ" not in asked[-1])
check("S84 the same facts give the same gist",
      G.build_gist(fresh.log, rt.nodes(), [], x["conversation_id"]) ==
      G.build_gist(fresh.log, rt.nodes(), [], x["conversation_id"]))
rb._ollama_ask = real_ollama
pr.retrieve_pilot = fake_retrieve
c = answer(GOOD)
said = c["gist"]["sentences"]
same = [s for s in said if s.startswith(L.GIST_SAME_SECTIONS.split("%")[0])]
check("S85 earlier questions on the same sections, and their refusals, are counted",
      same and "in 0 of them" not in same[0] and c["gist"]["turns"])
check("S86 certified entries on the same sections are counted, and the vouched share is named",
      any(s.startswith(L.GIST_ENTRIES.split("%")[0]) for s in said)
      and any(s.startswith(L.GIST_VOUCHED.split("%")[0]) for s in said) and len(said) <= S.GIST_MAX_SENTENCES)
check("S87 the heading says truly whether the model was given the gist: Talk was, drafting not yet",
      x["gist_heading"] == L.GIST_HEADING and c["gist_heading"] == L.GIST_HEADING_NOT_GIVEN)
check("S88 an answer lists the section it drew on, with its standing read from the chain",
      c["sources"] and c["sources"][0]["chunk_id"] == "copper#melting" and c["sources"][0]["standing"] == "vouched"
      and c["sources"][0]["excerpt"] == TEXT[:S.SOURCE_EXCERPT_CHARS])
check("S89 a Talk answer lists the sections it was given, vouched ones as vouched",
      [s["chunk_id"] for s in z["sources"]] == ["glossary#steering"] and z["sources"][0]["standing"] == "vouched")
check("S90 a Talk answer the corpus does not cover lists no sources", x["sources"] == [])
mixed = {"stage": "Drafts", "chunks": [
    {"text": "t", "metadata": {"chunk_id": "drafts#wg", "trust": "claude_draft", "stage": "Drafts"}},
    {"text": "u", "metadata": {"chunk_id": "x#label-only", "trust": "reviewed", "stage": "Reference"}}]}
check("S91 a baseline draft in Drafts reads as working ground, a label alone never as vouched",
      [s["standing"] for s in core.sources_of(mixed)] == ["working_ground", "drafted"])
svc.reject(c["answer_id"])

check("S27 live record md5 unchanged", md5_of(S.LIVE_DB) == live_before)
print("\n%d of %d assertions passed" % (sum(results), len(results)))
