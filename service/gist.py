"""Reflecting gist (decisions 26, 27, 29, 35 and 37): what the record and the conversation log say about a question,
written by code as plain sentences before the model answers. The gist orients; it is never evidence. It is built
fresh for each question from named facts only: a turn's question, care, state, sources and outcome, its kind and
what it corrects, and the record's vouches, withdrawals and certified entries with their sources. It never reads a
turn's gist_commentary and never reads an earlier gist. The same inputs always give the same gist. The wording is
kept in labels.py; the caps are set in settings.py."""
import labels as L

# The only fields of a turn the gist reads (decision 29: commentary is never read).
TURN_FIELDS = ("question", "care", "state", "sources", "outcome", "corrects")


def turn_facts(turn):
    """A turn reduced to the named facts the gist may use."""
    record = turn.get("record") or {}
    facts = {name: record.get(name) for name in TURN_FIELDS}
    facts.update(turn_id=turn["turn_id"], conversation_id=turn["conversation_id"], kind=turn["kind"],
                 seq=turn["seq"])
    return facts


def all_turns(log):
    """Every turn of every conversation, as named facts, in the order they were written."""
    turns = []
    for conversation in log.history():
        for turn in log.read_conversation(conversation["conversation_id"]) or []:
            turns.append(turn_facts(turn))
    return sorted(turns, key=lambda t: t["seq"])


def section_ids(t):
    """The chunk ids of the sections a turn drew on."""
    return {s.get("chunk_id") for s in (t.get("sources") or []) if s.get("chunk_id")}


def refused(t):
    """True when the checks refused a sentence in this turn."""
    return bool((t.get("outcome") or {}).get("refused"))


def entry_sections(node):
    """The chunk ids a certified entry rests on, from the sources its approval recorded."""
    verdict = (node.get("payload") or {}).get("verdict") or {}
    return {s.get("chunk_id") for s in (verdict.get("sources") or []) if s.get("chunk_id")}


def build_gist(log, nodes, sections, conversation_id=None, vouched=None, due=None,
               earlier_max=3, max_sentences=5):
    """The gist for one question. sections are the metadata of the sections the answer rests on; nodes are the
    record's visible nodes; vouched and due come from the chain's current vouches. Returns the sentences and the
    turns and nodes they rest on, so a person can check every sentence against the facts behind it."""
    vouched, due = vouched or {}, due or {}
    ids = sorted({m.get("chunk_id") for m in sections if m.get("chunk_id")})
    targets = set(ids) | {m.get("stable_id") for m in sections if m.get("stable_id")}
    turns = all_turns(log)
    by_id = {t["turn_id"]: t for t in turns}
    sentences, used_turns, used_nodes = [], [], []

    # Corrections made to earlier answers that drew on the same sections.
    corrections = [t for t in turns if t["kind"] == "correction"
                   and section_ids(by_id.get(t.get("corrects"), {})) & set(ids)]
    if corrections:
        sentences.append(L.GIST_CORRECTIONS % len(corrections))
        used_turns += [t["turn_id"] for t in corrections]

    # Certified entries resting on the same sections, and how many were later superseded.
    entries = [n for n in nodes if n.get("action") == "certified_entry" and entry_sections(n) & set(ids)]
    if entries:
        later = [n for n in entries if n.get("superseded_by")]
        sentences.append(L.GIST_ENTRIES % (len(entries), len(later)))
        used_nodes += [n["node_id"] for n in entries]

    # Vouches withdrawn from these sections, with the reason given.
    for n in nodes:
        p = n.get("payload") or {}
        if n.get("action") == "withdraw_vouch" and p.get("target") in targets:
            sentences.append(L.GIST_WITHDRAWN % (p["target"], p.get("reason", "")))
            used_nodes.append(n["node_id"])

    # Vouches past their check-again-by date.
    for target in sorted(t for t in due if t in targets):
        sentences.append(L.GIST_DUE % target)
        used_nodes.append(due[target].get("node_id"))

    # Earlier questions anywhere that drew on the same sections, and how many had a sentence refused.
    same = [t for t in turns if t["kind"] == "turn" and section_ids(t) & set(ids)]
    if same:
        sentences.append(L.GIST_SAME_SECTIONS % (len(same), len([t for t in same if refused(t)])))
        used_turns += [t["turn_id"] for t in same]

    # Earlier questions in this conversation, the most recent last.
    here = [t for t in turns if t["kind"] == "turn" and t["conversation_id"] == conversation_id]
    for t in here[-earlier_max:]:
        sentences.append(L.GIST_ASKED_HERE % t["question"])
        used_turns.append(t["turn_id"])

    # How many of the sections behind this answer are vouched for, and by whom.
    held = [vouched[t] for t in sorted(targets) if t in vouched]
    if held:
        names = ", ".join(sorted({v.get("voucher", "") for v in held}))
        sentences.append(L.GIST_VOUCHED % (len(held), len(ids), names))
        used_nodes += [v.get("node_id") for v in held]

    if not sentences:
        sentences = [L.GIST_NOTHING_YET]
    return {"sentences": sentences[:max_sentences], "turns": sorted(set(used_turns)),
            "nodes": sorted({n for n in used_nodes if n})}


def as_text(gist):
    """The gist as the plain text given to the model and kept in the log as commentary."""
    return "\n".join(gist["sentences"])
