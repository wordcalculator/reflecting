"""Reflecting service: the rules every front end shares, described in service/CONTRACT.md.
The service checks questions and scope, searches, drafts, runs the gate, applies the trust rule,
holds each answer and its verdict, and is the only place that approves into the record.
Front ends call these functions and display what comes back."""
import os
import re
import sqlite3
import sys
import threading
import time
import uuid
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/reflecting/corpus_pilot"))
sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
sys.path.insert(0, HERE)

import settings as S
import labels as L
import convlog
import prompts as P
import gist as G
import reflecting_base as rb
import reflecting_tangle as rt
import pilot_retrieval as pr
import maker_core as mc

# Search and drafting are always called through their modules (pr.retrieve_pilot, rb.draft_items),
# so a test that puts a stand-in on the module reaches the service too.


class Refusal(Exception):
    """A refusal named in the contract, carrying its plain sentence from labels.py."""

    def __init__(self, name, detail=None):
        self.name = name
        self.detail = detail
        self.text = L.refusal_text(name, detail)
        super().__init__(self.text)


def check_question(question):
    """The question with its spaces trimmed, or a refusal when it is empty or too long."""
    question = (question or "").strip()
    if not question:
        raise Refusal("empty_question")
    if len(question) > S.QUESTION_MAX_CHARS:
        raise Refusal("question_too_long")
    return question


def check_scope(stage, group):
    """Accepts a known stage, and a known group only on a stage that carries groups."""
    if stage not in S.STAGES:
        raise Refusal("unknown_stage")
    if group and group not in S.GROUPS:
        raise Refusal("unknown_group")
    if group and stage not in S.GROUPED_STAGES:
        raise Refusal("group_needs_drafts")


def check_any_scope(stage, group):
    """With no stage, every stage is searched, and a topic, when given, must be a known one.
    With a stage, the usual scope rules apply."""
    if stage is None:
        if group and group not in S.GROUPS:
            raise Refusal("unknown_group")
        return
    check_scope(stage, group)


def search_all(question, group=None):
    """Every stage at once (ALL_AT_ONCE_STAGES: Drafts and Reference; History only when chosen, decision 31),
    or Drafts alone when a topic is chosen, because topics belong to Drafts.
    Each stage finds its own rare keywords. Results are kept as a list, so a section found in two stages
    is kept twice and never overwritten; each carries its stage. Meaning results are merged by score and the
    best MEANING_RESULTS kept, the same number drafting gets from one stage; keyword-only results are capped
    at the keyword limit, those matching the most rare terms first."""
    stages = [s for s in S.STAGES if s in S.GROUPED_STAGES] if group else list(S.ALL_AT_ONCE_STAGES)
    terms, meaning, keyword_only = [], [], []
    for stage in stages:
        result = pr.retrieve_pilot(question, k=S.MEANING_RESULTS, collection=S.STAGES[stage], group=group or None)
        for term in result["terms"]:
            if term not in terms:
                terms.append(term)
        for e in result["content"]:
            e = dict(e)
            e["metadata"] = dict(e.get("metadata", {}), stage=stage)
            (meaning if e["score"] is not None else keyword_only).append(e)
    meaning.sort(key=lambda e: -e["score"])
    keyword_only.sort(key=lambda e: len(e["found_by"]), reverse=True)
    kept = keyword_only[:S.KEYWORD_LIMIT]
    return terms, meaning[:S.MEANING_RESULTS], kept, len(keyword_only) - len(kept)


def search_talk(question, group=None):
    """Talk's search with no stage chosen (decision 47): every stage at once, as search_all, and then the meaning
    results of each stage in TALK_LEADING_STAGES (History) when its best scores above the best found so far, merged
    by score and capped as before. Those stages give meaning results only, since a keyword hit on a defined term is
    given to the model first. With a topic, Drafts alone is searched, as in search_all."""
    terms, meaning, kept, dropped = search_all(question, group)
    if group:
        return terms, meaning, kept, dropped
    for stage in S.TALK_LEADING_STAGES:
        result = pr.retrieve_pilot(question, k=S.MEANING_RESULTS, collection=S.STAGES[stage], terms=[])
        found = sorted([dict(e, metadata=dict(e.get("metadata", {}), stage=stage))
                        for e in result["content"] if e["score"] is not None], key=lambda e: -e["score"])
        if found and (not meaning or found[0]["score"] > meaning[0]["score"]):
            meaning = sorted(meaning + found, key=lambda e: -e["score"])[:S.MEANING_RESULTS]
    return terms, meaning, kept, dropped


def relied_on(meaning, keyword_only):
    """The sections an answer can honestly rest on, by Talk's own rule (decisions 30 and 32): keyword hits on a term
    the glossary defines, and meaning results at or above Talk's line. Returns (defined-term hits, strong results)."""
    defined = {t.lower() for t in (rb.load_key_terms() or [])}
    hits = [e for e in keyword_only
            if any(f.startswith("keyword:") and f[len("keyword:"):].lower() in defined for f in e["found_by"])]
    strong = [e for e in meaning if e["score"] >= S.TALK_COVERED_SCORE]
    return hits, strong


# A sentence ends with . ! or ?, perhaps followed by a closing quotation mark or bracket, and then a space or the
# end of the text. A full stop straight after a digit is not counted, so "1085.5" and a list's "2." are not endings.
_SENTENCE_END = re.compile(r"(?<![0-9])[.!?][\"')\]\u201d\u2019]*(?=\s|$)")


def trim_cut_answer(text):
    """Talk's answer with a clean ending. An answer whose last character closes a sentence is returned as it came.
    An answer cut off by the length cap is trimmed back to its last complete sentence and marked with
    labels.TALK_CUT_SHORT; when it holds no complete sentence at all, it is kept whole and marked."""
    text = (text or "").strip()
    ends = [m.end() for m in _SENTENCE_END.finditer(text)]
    if not text or (ends and ends[-1] == len(text)):
        return text
    kept = text[:ends[-1]] if ends else text
    return kept + " " + L.TALK_CUT_SHORT


def talk_ending(reply):
    """Talk's answer as shown (November 23). When the model reports that the length limit stopped it (done_reason
    "length"), the answer is trimmed to its last full sentence and marked; every other answer is shown whole,
    exactly as the model gave it."""
    text = reply if isinstance(reply, str) else repr(reply)
    if getattr(reply, "done_reason", None) == "length":
        return trim_cut_answer(text)
    return text.strip()


# Item 5 (November 23): questions about the corpus itself are answered by code from a catalogue of the stages.
_CATALOGUE_SCOPE = re.compile(r"\b(corpus|documents?|sections?|subjects?|topics?|groups?|stages?)\b", re.I)
_CATALOGUE_COUNT = re.compile(r"\b(how many|number of|count|list|least|fewest|largest|biggest|smallest)\b"
                              r"|\bmost (common|frequent|often|covered)\b|\b(occurs?|appears?|has) the most\b"
                              r"|\bthe most (documents|sections)\b", re.I)
_CATALOGUE_OVERVIEW = re.compile(r"\b(what|which)\b.*\b(subjects|topics|documents|groups)\b.*"
                                 r"\b(cover|covers|contain|contains|hold|holds|are there|are in)\b"
                                 r"|\bwhat does the corpus (contain|cover|hold)\b", re.I)
_CATALOGUE_EXCLUDE = re.compile(r"\b(mention|mentions|say|says|said|explain|about|mean|means)\b", re.I)


def is_catalogue_question(question):
    """True when a question names the corpus or its parts and asks to count or list them, or what the corpus covers.
    A question about what something says or means is an ordinary question, so it is left to search."""
    q = question or ""
    return (bool(_CATALOGUE_SCOPE.search(q)) and bool(_CATALOGUE_COUNT.search(q) or _CATALOGUE_OVERVIEW.search(q))
            and not _CATALOGUE_EXCLUDE.search(q))


def catalogue():
    """Every stage's documents, read from its collection as it stands now: for each stage in settings order, its
    documents, each with its title, its group and its number of sections."""
    stages = []
    for stage, collection in S.STAGES.items():
        docs = {}
        for c in pr.load_chunks(collection):
            meta = c.get("metadata", {})
            key = meta.get("stable_id") or meta.get("title")
            doc = docs.setdefault(key, {"title": meta.get("title") or key, "group": meta.get("group"), "sections": 0})
            doc["sections"] += 1
        stages.append({"stage": stage, "documents": list(docs.values())})
    return stages


def _and_list(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _count(n, noun):
    return "%d %s%s" % (n, noun, "" if n == 1 else "s")


def catalogue_answer(stages):
    """The catalogue in plain sentences, written by code from labels.py: the corpus (Drafts) by topic group, its
    largest group, the documents with the most sections, the other stages' sizes, then each group's documents."""
    by_stage = {s["stage"]: s["documents"] for s in stages}
    corpus = by_stage.get("Drafts", [])
    groups = list(S.GROUPS) + sorted({d["group"] for d in corpus if d["group"] and d["group"] not in S.GROUPS})
    counts = [(g, sum(1 for d in corpus if d["group"] == g)) for g in groups]
    counts = sorted([gc for gc in counts if gc[1]], key=lambda gc: -gc[1])
    sentences = [L.CATALOGUE_CORPUS % (_count(len(corpus), "document"), _count(sum(d["sections"] for d in corpus),
                                       "section"), _count(len(counts), "topic group"),
                                       ", ".join("%s %d" % gc for gc in counts))]
    if counts:
        top = [g for g, n in counts if n == counts[0][1]]
        sentences.append((L.CATALOGUE_LARGEST if len(top) == 1 else L.CATALOGUE_LARGEST_TIED)
                         % (_and_list(top), _count(counts[0][1], "document")))
    ranked = sorted(corpus, key=lambda d: (-d["sections"], d["title"]))
    # Every document tied with the third is named, so the list never implies there are no others (November 23).
    most = [d for d in ranked if d["sections"] >= ranked[min(2, len(ranked) - 1)]["sections"]] if ranked else []
    if most:
        sentences.append(L.CATALOGUE_MOST_SECTIONS % _and_list(["%s (%d)" % (d["title"], d["sections"]) for d in most]))
    others = ["%s holds %s" % (s["stage"], _count(len(s["documents"]), "document"))
              for s in stages if s["stage"] != "Drafts"]
    if others:
        sentences.append(L.CATALOGUE_OTHER_STAGES % _and_list(others))
    lines = [L.CATALOGUE_GROUP_LINE % (g, ", ".join(sorted(d["title"] for d in corpus if d["group"] == g)))
             for g, _ in counts]
    return L.CATALOGUE_OPENING + " ".join(sentences) + ("\n\n" + "\n".join(lines) if lines else "")


# November 23 (option B): a question that refers back to an earlier answer is given that answer, marked as unchecked.
_REFERS_BACK = re.compile(r"\b(earlier|before|previous|previously|you just|you (said|identified|listed|gave|mentioned"
                          r"|suggested|wrote|described)|your last answer|above|(those|these) (steps|points|ideas|questions"
                          r"|examples)|that (idea|answer|list|outline|story|point|step|example)|the (first|second|third"
                          r"|fourth|fifth|sixth|last) (step|point|one|example)|expand on (that|this|it)|more about (that"
                          r"|this|it)|go on|continue)\b", re.I)
_ACKNOWLEDGEMENT = re.compile(r"^\s*(really |very |that is |that.s )?(good|great|nice|excellent|perfect|thanks|"
                              r"thank you|ok|okay|yes|agreed|interesting)\b[\w\s,.!]{0,25}$", re.I)


def refers_back(question):
    """True when a question points back to an earlier answer, or is a short acknowledgement standing alone.
    "That" alone is not enough, since it often points inside the question itself."""
    q = question or ""
    return bool(_REFERS_BACK.search(q) or _ACKNOWLEDGEMENT.match(q))


def talk_material(meaning, keyword_only):
    """Decision 30: code judges whether the corpus covers a question. Covered when a meaning result reaches the
    covered score, or a keyword hit is on a term the glossary defines. Returns the sections to give the model
    (defined-term hits first, then strong meaning results), whether it is covered, and the best meaning score.
    November 23: the meaning results given are those within TALK_MARGIN of the best, so a section that only
    touches the question stays out of the answer; whether the question is covered is judged as before."""
    hits, strong = relied_on(meaning, keyword_only)
    best = max([e["score"] for e in meaning] or [0.0])
    covered = bool(hits) or bool(strong)
    close = [e for e in strong if round(best - e["score"], 6) <= S.TALK_MARGIN]
    chosen = hits[:S.TALK_DEFINED_HITS] + close[:S.TALK_MEANING_RESULTS] if covered else []
    return chosen, covered, best


def familiarity(meaning, keyword_only):
    """Decision 32: the Familiarity dial, on the same line as Talk. High from FAMILIAR_SCORE; middle when Talk
    calls the question covered (a meaning score from TALK_COVERED_SCORE, or a defined-term hit); low otherwise.
    Returns a band key that labels.BANDS names."""
    _, covered, best = talk_material(meaning, keyword_only)
    if best >= S.FAMILIAR_SCORE:
        return "high"
    return "middle" if covered else "low"


def current_vouches():
    """Decision 33: what the chain says is vouched for today, read in order from the vouch and withdraw_vouch nodes.
    Returns (vouched, due): each maps a section's chunk id or a document's stable id to its vouch. A vouch whose
    check-again-by date has passed has lapsed: it is listed as due, and no longer counts."""
    today = date.today().isoformat()
    held = {}
    for n in rt.nodes(domain="standing"):
        p = n["payload"]
        if n["action"] == "vouch":
            held[p["target"]] = dict(p, node_id=n["node_id"], at=n["created_at"])
        elif n["action"] == "withdraw_vouch":
            held.pop(p["target"], None)
    vouched = {t: v for t, v in held.items() if not v.get("check_again_by") or v["check_again_by"] >= today}
    return vouched, {t: v for t, v in held.items() if t not in vouched}


def standing(meta, stage=None, vouched=None):
    """Decision 33: a section's standing. Vouched when the chain holds a current vouch for the section or its whole
    document; working ground when it is a baseline draft in a working-ground stage; drafted otherwise. A front-matter
    label alone never vouches. Code reads standing; only a person, through vouch(), raises it."""
    if vouched is None:
        vouched = current_vouches()[0]
    if meta.get("chunk_id") in vouched or meta.get("stable_id") in vouched:
        return "vouched"
    if meta.get("trust") in S.WORKING_GROUND_TRUST and (meta.get("stage") or stage) in S.WORKING_GROUND_STAGES:
        return "working_ground"
    return "drafted"


def source_trust(sections, stage=None, vouched=None):
    """Decision 33: the Source trust dial from the sections an answer draws on. Returns a band key that
    labels.BANDS names, and the share of vouched sections. With none vouched, the dial reads working ground
    when any section is working ground, and none otherwise."""
    if vouched is None:
        vouched = current_vouches()[0]
    kinds = [standing(e.get("metadata", {}), stage, vouched) for e in sections]
    share = kinds.count("vouched") / len(kinds) if kinds else 0.0
    if share == 0:
        return ("working_ground" if "working_ground" in kinds else "none"), 0.0
    if share < S.SOURCE_TRUST_MIDDLE:
        return "low", round(share, 3)
    return ("middle" if share < S.SOURCE_TRUST_HIGH else "high"), round(share, 3)


def lights(familiarity_band, vouched_share, verdict=None, web=False):
    """The four warning lights, each on only when something needs attention."""
    items = (verdict or {}).get("items", [])
    return {"outside_corpus": familiarity_band == "low", "web_used": bool(web),
            "nothing_vetted": vouched_share == 0, "check_failed": any(it.get("verdict") != "pass" for it in items)}


def sources_of(a):
    """The sections an answer drew on, each with its title, section, stage, trust label, an excerpt, and its
    standing read from the chain (decision 33), for Information to show. Empty while the answer is worked on."""
    chunks = a.get("chunks") or []
    if not chunks:
        return []
    vouched = current_vouches()[0]
    found = []
    for c in chunks:
        meta = c.get("metadata", {})
        found.append({"chunk_id": meta.get("chunk_id"), "title": meta.get("title"), "section": meta.get("section"),
                      "stage": meta.get("stage") or a.get("stage"), "trust": meta.get("trust"),
                      "standing": standing(meta, a.get("stage"), vouched),
                      "excerpt": (c.get("text") or "")[:S.SOURCE_EXCERPT_CHARS]})
    return found


def readings_of(a):
    """The Source trust dial and the lights for an answer, from the sections it rests on: what Talk was given, or for
    careful and record what Talk's rule counts as relied on. None while working or after an error."""
    if a.get("state") not in ("ready", "deciding", "decided"):
        return {"source_trust": None, "vouched_share": None, "lights": None}
    if a.get("mode") == "catalogue":
        # A count made by code rests on no section's text, so no light needs attention (item 5).
        return {"source_trust": "none", "vouched_share": 0.0,
                "lights": {"outside_corpus": False, "web_used": False, "nothing_vetted": False,
                           "check_failed": False}}
    band, share = source_trust(a.get("trust_sections", a.get("chunks", [])), a.get("stage"))
    return {"source_trust": band, "vouched_share": share,
            "lights": lights(a.get("familiarity"), share, a.get("verdict"), a.get("web"))}


def search(question, stage, group=None):
    """Meaning plus keyword retrieval within one stage and, optionally, one group. Keeps every
    meaning result and the keyword-only sections that match the most rare terms, up to the keyword limit."""
    result = pr.retrieve_pilot(question, k=S.MEANING_RESULTS, collection=S.STAGES[stage], group=group or None)
    meaning = [e for e in result["content"] if e["score"] is not None]
    keyword_only = [e for e in result["content"] if e["score"] is None]
    keyword_only.sort(key=lambda e: len(e["found_by"]), reverse=True)
    kept = keyword_only[:S.KEYWORD_LIMIT]
    return result["terms"], meaning, kept, len(keyword_only) - len(kept)


def apply_trust(verdict, chunks, question, mode=None, stage=None, vouched=None):
    """The source rule and the relevance display, added beside the gate's own verdict (decision 33). A source is
    cleared when it is vouched; in the scratch record, working ground is cleared too. A sentence is approvable only
    when it passed the gate and its source is cleared. Without a mode, only vouched sources are cleared."""
    if vouched is None:
        vouched = current_vouches()[0]
    rows = []
    for item in verdict.get("items", []):
        index = item.get("source_index")
        meta = chunks[index].get("metadata", {}) if index is not None else {}
        level = standing(meta, stage, vouched)
        rows.append({"index": item["index"], "chunk_id": meta.get("chunk_id"), "trust": meta.get("trust"),
                     "standing": level,
                     "trust_ok": level == "vouched" or (mode == "scratch" and level == "working_ground"),
                     "relevance": mc.relevance(question, item.get("quote") or item.get("sentence") or "")})
    return rows


def approvable_items(a):
    """Numbers of the sentences a person may approve: each passed the gate and comes from a cleared source.
    Only an answer asked for the record has any; a careful answer shows its checks but offers nothing to approve."""
    verdict = a.get("verdict")
    if not verdict or a["state"] != "ready" or a.get("care", "record") != "record":
        return []
    trust = {t["index"]: t for t in (a.get("trust") or [])}
    return [it["index"] for it in verdict.get("items", [])
            if it["verdict"] == "pass" and trust.get(it["index"], {}).get("trust_ok")]


def approvable(a):
    """The whole answer is approvable when every sentence is."""
    items = (a.get("verdict") or {}).get("items", [])
    return bool(items) and len(approvable_items(a)) == len(items)


def selected_verdict(verdict, chosen):
    """The part of the one verdict that covers the chosen sentences, with the selection recorded.
    Every chosen sentence passed every check, so the selection is certifiable as a whole."""
    items = [it for it in verdict["items"] if it["index"] in chosen]
    part = dict(verdict)
    part["items"] = items
    part["status"] = "certifiable"
    part["selection"] = {"approved": sorted(chosen),
                         "left_out": [it["index"] for it in verdict["items"] if it["index"] not in chosen],
                         "full_draft_status": verdict.get("status")}
    return part


def open_service(db_path, mode, log_path=None):
    """The service, bound to one record database and one conversation log in one mode. Opening the live record
    or the live log requires live mode. With no log path, the log for the mode is used."""
    return Service(db_path, mode, log_path)


class Service:
    def __init__(self, db_path, mode, log_path=None):
        if mode not in S.MODES:
            raise ValueError("mode must be one of %s" % sorted(S.MODES))
        is_live = os.path.realpath(db_path) == os.path.realpath(S.LIVE_DB)
        if is_live and mode != "live":
            raise ValueError("refusing to open the live record in %s mode" % mode)
        if mode == "live" and not is_live:
            raise ValueError("live mode must use the live record, %s" % S.LIVE_DB)
        log_path = log_path or S.LOGS[mode]
        log_is_live = os.path.realpath(log_path) == os.path.realpath(S.LIVE_LOG)
        if log_is_live and mode != "live":
            raise ValueError("refusing to open the live conversation log in %s mode" % mode)
        if mode == "live" and not log_is_live:
            raise ValueError("live mode must use the live conversation log, %s" % S.LIVE_LOG)
        self.log = convlog.ConversationLog(log_path)
        self.log_path = log_path
        self.db_path = db_path
        self.mode = mode
        self._answers = {}
        self._lock = threading.Lock()
        self._work = threading.Lock()
        self._use_db()
        rt.init_db()
        # The drafting model is chosen in settings.py; the base reads it from rb.DRAFT_MODEL on every call.
        rb.DRAFT_MODEL = S.DRAFT_MODEL
        # The line for reading "you" as Reflecting in search is chosen in settings.py too (item 4).
        pr.READ_AS_REFLECTING_SCORE = S.READ_AS_REFLECTING_SCORE

    def _use_db(self):
        # reflecting_tangle reads its database from rt.DB_PATH. The service sets that value from its own
        # path every time it touches the record, so the record used is always the one it was opened with.
        rt.DB_PATH = self.db_path

    # Reading.

    def info(self):
        return {"mode": self.mode, "db": self.db_path, "stages": list(S.STAGES),
                "all_at_once_stages": list(S.ALL_AT_ONCE_STAGES), "groups": S.GROUPS,
                "grouped_stages": sorted(S.GROUPED_STAGES), "cleared_trust": sorted(mc.CLEARED_TRUST),
                "care_levels": S.CARE_LEVELS, "check_labels": L.CHECK_LABELS, "status_text": L.STATUS_TEXT,
                "draft_model": rb.DRAFT_MODEL}

    def explore(self, question, stage=None, group=None):
        """Searches without drafting: one stage when a stage is given, otherwise every stage at once."""
        question = check_question(question)
        group = group or None
        check_any_scope(stage, group)
        try:
            if stage is None:
                terms, meaning, kept, dropped = search_all(question, group)
            else:
                terms, meaning, kept, dropped = search(question, stage, group)
        except Exception as e:
            raise Refusal("retrieval_failed", e)
        sections = []
        for e in meaning + kept:
            meta = e.get("metadata", {})
            sections.append({
                "chunk_id": meta.get("chunk_id"),
                "title": meta.get("title"),
                "section": meta.get("section"),
                "document_type": meta.get("document_type") or meta.get("kind"),
                "trust": meta.get("trust"),
                "status": meta.get("status"),
                "group": meta.get("group"),
                "stage": meta.get("stage") or stage,
                "score": None if e["score"] is None else round(float(e["score"]), 3),
                "found_by": e["found_by"],
                "text": e["text"],
            })
        note = L.NOTHING_MATCHED % (group or stage or "any stage") if not sections else None
        fam = familiarity(meaning, kept)
        band, share = source_trust(sum(relied_on(meaning, kept), []), stage)
        return {"question": question, "stage": stage, "group": group, "terms": terms,
                "by_meaning": len(meaning), "keyword_only_kept": len(kept),
                "keyword_only_dropped": dropped, "sections": sections, "note": note,
                "familiarity": fam, "source_trust": band, "vouched_share": share, "lights": lights(fam, share)}

    def read_records(self, limit=50):
        self._use_db()
        # Decision 34: newest first, hidden ones included and marked, each with its state read from the chain.
        recent = list(reversed(rt.nodes(include_hidden=True)))[:int(limit)]
        return [{"node_id": n["node_id"], "session_id": n["session_id"], "action": n["action"], "member": n["member"],
                 "created_at": n["created_at"], "superseded_by": n["superseded_by"], "status": n["status"],
                 "labels": n["labels"], "snippet": (n["content"] or "")[:160], "verified": self._verified(n["node_id"])}
                for n in recent]

    def verify_record(self, node_id):
        self._use_db()
        if rt.get_node(node_id) is None:
            raise Refusal("unknown_record")
        return self._verified(node_id)

    # Standing (decision 33). Only a person calls these; code never raises standing on its own.

    def _targets(self):
        known = set()
        for collection in S.STAGES.values():
            for c in pr.load_chunks(collection):
                m = c.get("metadata", {})
                known.update(x for x in (m.get("chunk_id"), m.get("stable_id")) if x)
        return known

    def vouch(self, target, reason, check_again_by=None, rules_version=None):
        """A person vouches for a section (its chunk id) or a whole document (its stable id). Written as a node in
        the chain with the voucher's name, the date, the rules version, the reason and, for facts that change, a
        check-again-by date after today, written YYYY-MM-DD."""
        if not (reason or "").strip():
            raise Refusal("vouch_needs_reason")
        if check_again_by is not None:
            try:
                due = date.fromisoformat(check_again_by)
            except (TypeError, ValueError):
                raise Refusal("bad_check_date")
            if due <= date.today():
                raise Refusal("bad_check_date")
        if target not in self._targets():
            raise Refusal("unknown_section", target)
        self._use_db()
        payload = {"target": target, "voucher": S.VOUCHER, "rules_version": rules_version or S.RULES_VERSION,
                   "reason": reason.strip(), "check_again_by": check_again_by}
        node_id = rt.write_node("standing_%s" % target, S.VOUCHER, "vouch",
                                "%s vouched for %s: %s" % (S.VOUCHER, target, reason.strip()), payload, "standing")
        return dict(payload, status="vouched", node_id=node_id)

    def withdraw_vouch(self, target, reason):
        """A person takes a vouch back, with a reason. The vouch stays in the chain; it no longer counts."""
        if not (reason or "").strip():
            raise Refusal("vouch_needs_reason")
        self._use_db()
        vouched, due = current_vouches()
        if target not in vouched and target not in due:
            raise Refusal("not_vouched", target)
        payload = {"target": target, "voucher": S.VOUCHER, "rules_version": S.RULES_VERSION, "reason": reason.strip()}
        node_id = rt.write_node("standing_%s" % target, S.VOUCHER, "withdraw_vouch",
                                "%s withdrew the vouch for %s: %s" % (S.VOUCHER, target, reason.strip()),
                                payload, "standing")
        return {"status": "withdrawn", "target": target, "node_id": node_id}

    def vouches(self):
        """What is vouched for today, and what is due for a check because its date has passed."""
        self._use_db()
        vouched, due = current_vouches()
        return {"vouched": vouched, "due": due}

    def _verified(self, node_id):
        try:
            return rt.verify_node(node_id) is True
        except Exception:
            return False

    # Asking. ask() is start_ask() then finish_ask(); a front end that must answer at once
    # (the test bench) calls start_ask, runs finish_ask in the background, and reads get_answer.

    def start_ask(self, question, stage=None, group=None, care="record", web=False, conversation_id=None):
        """Checks the question, reserves the one working slot, and returns the new answer's id.
        With no stage, every stage is searched."""
        question = check_question(question)
        group = group or None
        check_any_scope(stage, group)
        if care not in S.CARE_LEVELS:
            raise ValueError("care must be one of %s" % S.CARE_LEVELS)
        if web and not S.WEB_ENABLED:
            raise Refusal("web_disabled")
        if conversation_id is not None and self.log.read_conversation(conversation_id) is None:
            raise Refusal("unknown_conversation")
        if not self._work.acquire(blocking=False):
            raise Refusal("busy")
        answer_id = uuid.uuid4().hex[:12]
        with self._lock:
            self._answers[answer_id] = {"state": "working", "question": question, "stage": stage,
                                        "group": group, "care": care, "web": web,
                                        "conversation_id": conversation_id, "started": time.time()}
        return answer_id

    def finish_ask(self, answer_id):
        """Searches, drafts, runs the gate and applies the trust rule; always frees the working slot."""
        a = self._answers[answer_id]
        try:
            if a["care"] == "talk":
                self._finish_talk(a)
                return self._finished(a, answer_id)
            if is_catalogue_question(a["question"]):
                self._answer_catalogue(a)
                return self._finished(a, answer_id)
            if a["stage"] is None:
                _, meaning, kept, _ = search_all(a["question"], a.get("group"))
            else:
                _, meaning, kept, _ = search(a["question"], a["stage"], a.get("group"))
            chunks = [{"text": e["text"], "metadata": e.get("metadata", {})} for e in meaning + kept]
            if not chunks:
                raise RuntimeError("nothing in %s matched this question; the search was not widened"
                                   % (a.get("group") or a["stage"] or "any stage"))
            # Decision 27: the gist is built before drafting and shown with the answer; drafting does not
            # receive it yet (Talk does).
            self._gist(a, chunks)
            drafted = rb.draft_items(a["question"], chunks, max_claims=S.DRAFT_MAX_CLAIMS)
            verdict = rb.verify_candidate(a["question"], drafted["items"], drafted["origin"], chunks)
            trust = apply_trust(verdict, chunks, a["question"], self.mode, a["stage"])
            with self._lock:
                a.update(state="ready", chunks=chunks, mode=drafted["mode"],
                         origin=drafted["origin"], verdict=verdict, trust=trust,
                         trust_sections=sum(relied_on(meaning, kept), []),
                         familiarity=familiarity(meaning, kept))
        except Exception as e:
            with self._lock:
                a.update(state="error", error=str(e))
        finally:
            if a["care"] != "talk":
                self._work.release()
        return self._finished(a, answer_id)

    def _finished(self, a, answer_id):
        """Frees the working slot for a talk answer (the others free it in finish_ask), logs the turn once,
        and returns the answer."""
        if a["care"] == "talk" and not a.get("_slot_freed"):
            a["_slot_freed"] = True
            self._work.release()
        if not a.get("_logged"):
            a["_logged"] = True
            self._log_turn(a)
        return self.get_answer(answer_id)

    def _answer_catalogue(self, a):
        """A question about the corpus itself, at any care level (decision 43): code writes the answer from the
        catalogue, with no search and no model; it carries no verdict, so nothing in it is approvable."""
        text = catalogue_answer(catalogue())
        with self._lock:
            a.update(state="ready", chunks=[], mode="catalogue", origin="catalogue", verdict=None,
                     trust=None, text=text, covered=True, best_meaning=None, familiarity="high")

    def _finish_talk(self, a):
        """Talk (decision 30): search, let code judge coverage, ask the model with the matching prompt. No checks
        run and nothing is approvable. A failure becomes the answer's error, as for the other levels.
        A question about the corpus itself is answered by code from the catalogue, with no search and no model."""
        try:
            if is_catalogue_question(a["question"]):
                self._answer_catalogue(a)
                return
            earlier = self._earlier_answer(a)
            # A question that refers back is searched with the earlier question's words (option C, November 23),
            # so the sections given are the ones the earlier answer was built from.
            searched = earlier["question"] if earlier and earlier.get("question") else a["question"]
            # With no stage chosen, History joins when it is the best match (decision 47).
            if a["stage"] is None:
                _, meaning, kept, _ = search_talk(searched, a.get("group"))
            else:
                _, meaning, kept, _ = search(searched, a["stage"], a.get("group"))
            chosen, covered, best = talk_material(meaning, kept)
            chunks = [{"text": e["text"], "metadata": e.get("metadata", {})} for e in chosen]
            note = G.as_text(self._gist(a, chunks))
            earlier_block = P.TALK_EARLIER.format(answer=earlier["text"]) if earlier else ""
            if covered:
                material = "\n---\n".join(e["text"][:S.TALK_SECTION_CHARS] for e in chosen)
                reply = rb._ollama_ask(P.TALK_COVERED.format(material=material, gist=note,
                                                             earlier=earlier_block, question=a["question"]),
                                       num_predict=S.TALK_NUM_PREDICT)
                text = talk_ending(reply)
            else:
                reply = rb._ollama_ask(P.TALK_GENERAL.format(gist=note, earlier=earlier_block,
                                                             question=a["question"]),
                                       num_predict=S.TALK_NUM_PREDICT)
                text = L.NOT_COVERED_OPENING + talk_ending(reply)
            with self._lock:
                a.update(state="ready", chunks=chunks, mode="talk", origin="talk", verdict=None, trust=None,
                         text=text, covered=covered, best_meaning=round(float(best), 3),
                         familiarity=familiarity(meaning, kept))
        except Exception as e:
            with self._lock:
                a.update(state="error", error=str(e))

    def _earlier_answer(self, a):
        """The latest earlier answer of this conversation, when the question refers back to one; otherwise None.
        Read from the conversation log, cut to TALK_EARLIER_CHARS, and kept on the answer for Information."""
        if not a.get("conversation_id") or not refers_back(a["question"]):
            return None
        for turn in reversed(self.log.read_conversation(a["conversation_id"]) or []):
            text = "\n".join(part for part in (turn.get("record", {}).get("answer") or []) if part).strip()
            if text:
                earlier = {"turn_id": turn.get("turn_id"), "text": text[:S.TALK_EARLIER_CHARS],
                           "question": turn.get("record", {}).get("question")}
                with self._lock:
                    a["earlier_answer"] = earlier
                return earlier
        return None

    def _gist(self, a, chunks):
        """Decision 27: the gist for this answer, built by code from the record's and the log's facts before the
        model answers, kept on the answer and returned. Built fresh each time; never from an earlier gist."""
        self._use_db()
        vouched, due = current_vouches()
        built = G.build_gist(self.log, rt.nodes(), [c.get("metadata", {}) for c in chunks],
                             a.get("conversation_id"), vouched, due, S.GIST_EARLIER_MAX, S.GIST_MAX_SENTENCES)
        with self._lock:
            a["gist"] = built
        return built

    def _log_turn(self, a):
        """Writes the facts of a finished answer to the conversation log as one turn. A failure to write is
        kept on the answer and shown, never hidden; the answer itself is unaffected."""
        verdict = a.get("verdict") or {}
        items = verdict.get("items", [])
        record = {
            "question": a["question"], "care": a["care"], "web": a.get("web", False),
            "group": a.get("group"), "stage": a.get("stage"), "state": a["state"], "error": a.get("error"),
            "answer": [a["text"]] if a.get("text") else [it.get("sentence") for it in items],
            "covered": a.get("covered"),
            "earlier_turn_id": (a.get("earlier_answer") or {}).get("turn_id"),
            "familiarity": a.get("familiarity"),
            "source_trust": readings_of(a)["source_trust"],
            "sources": [{"stage": c.get("metadata", {}).get("stage") or a.get("stage"),
                         "chunk_id": c.get("metadata", {}).get("chunk_id"),
                         "trust": c.get("metadata", {}).get("trust")} for c in a.get("chunks", [])],
            "outcome": {"status": verdict.get("status"),
                        "passed": [it["index"] for it in items if it.get("verdict") == "pass"],
                        "refused": [it["index"] for it in items if it.get("verdict") != "pass"]} if verdict else None,
        }
        if a.get("gist"):
            # Decision 29: the log keeps the gist only as commentary; convlog stores it as gist_commentary.
            record["gist"] = G.as_text(a["gist"])
        try:
            turn = self.log.append(a.get("conversation_id"), record)
            with self._lock:
                a.update(conversation_id=turn["conversation_id"], turn_id=turn["turn_id"])
        except Exception as e:
            with self._lock:
                a["log_error"] = str(e)

    # The conversation log, for History.

    def history(self):
        return self.log.history()

    def read_conversation(self, conversation_id):
        turns = self.log.read_conversation(conversation_id)
        if turns is None:
            raise Refusal("unknown_conversation")
        return turns

    def verify_log(self):
        return self.log.verify()

    def ask(self, question, stage=None, group=None, care="record", web=False, conversation_id=None):
        return self.finish_ask(self.start_ask(question, stage, group, care, web, conversation_id))

    def get_answer(self, answer_id):
        self._use_db()
        with self._lock:
            a = self._answers.get(answer_id)
            if a is None:
                raise Refusal("unknown_answer")
            readings = readings_of(a)
            return {
                "answer_id": answer_id,
                "state": a["state"],
                "question": a["question"],
                "stage": a["stage"],
                "group": a.get("group"),
                "care": a["care"],
                "elapsed": int(time.time() - a["started"]),
                "error": a.get("error"),
                "mode": a.get("mode"),
                "origin": a.get("origin"),
                "verdict": a.get("verdict"),
                "trust": a.get("trust"),
                "cleared_trust": sorted(mc.CLEARED_TRUST),
                "can_approve": approvable(a),
                "approvable_items": approvable_items(a),
                "decision": a.get("decision"),
                "node_id": a.get("node_id"),
                "text": a.get("text"),
                "covered": a.get("covered"),
                "best_meaning": a.get("best_meaning"),
                "familiarity": a.get("familiarity"),
                "source_trust": readings["source_trust"],
                "vouched_share": readings["vouched_share"],
                "lights": readings["lights"],
                "conversation_id": a.get("conversation_id"),
                "turn_id": a.get("turn_id"),
                "log_error": a.get("log_error"),
                "gist": a.get("gist"),
                "gist_heading": L.GIST_HEADING if a["care"] == "talk" else L.GIST_HEADING_NOT_GIVEN,
                "sources": sources_of(a),
                "earlier_answer": a.get("earlier_answer"),
            }

    # Deciding. approve() is the only function that writes to the certified record.

    def reject(self, answer_id):
        with self._lock:
            a = self._answers.get(answer_id)
            if a is None:
                raise Refusal("unknown_answer")
            if a["state"] != "ready":
                raise Refusal("not_waiting")
            a.update(state="decided", decision="rejected")
        return {"status": "rejected"}

    def approve(self, answer_id, items=None):
        """Writes the chosen sentences (all of them when items is None) to the record. Each must have
        passed the gate and come from a cleared source; any refusal leaves the answer waiting, unchanged."""
        with self._lock:
            a = self._answers.get(answer_id)
            if a is None:
                raise Refusal("unknown_answer")
            if a["state"] != "ready":
                raise Refusal("not_waiting")
            if a["care"] != "record":
                raise Refusal("not_for_the_record")
            allowed = approvable_items(a)
            all_items = [it["index"] for it in (a.get("verdict") or {}).get("items", [])]
            verdict, chunks, question = a["verdict"], a["chunks"], a["question"]
            chosen = set(all_items if items is None else items)
            if not chosen:
                raise Refusal("no_sentences")
            if not chosen <= set(all_items):
                raise Refusal("unknown_sentence")
            refused = sorted(i for i in chosen if i not in allowed)
            if refused:
                gate_failed = [i for i in refused
                               if next(it for it in verdict["items"] if it["index"] == i)["verdict"] != "pass"]
                if gate_failed:
                    raise Refusal("gate_refused", gate_failed)
                raise Refusal("source_not_cleared", refused)
            sources = [t for t in (a.get("trust") or []) if t["index"] in chosen]
            a["state"] = "deciding"

        try:
            self._use_db()
            result = rb.certify_content(question, None, retrieved_content=chunks,
                                        approved_by=S.VOUCHER,
                                        verdict=dict(selected_verdict(verdict, chosen), sources=sources,
                                                     mode=self.mode))
        except Exception as e:
            with self._lock:
                a["state"] = "ready"
            raise Refusal("certification_failed", e)

        with self._lock:
            a.update(state="decided",
                     decision="approved" if result.get("status") == "certified" else "failed",
                     node_id=result.get("node_id"))
        return {"status": result.get("status"), "node_id": result.get("node_id")}
