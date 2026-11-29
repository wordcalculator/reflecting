"""
reflecting_base.py — Reflecting's core: drafting, the gate and its eight checks, certification and supersession.
Narrative attestation lives here too. First extracted in Phase 0.

This module begins the Reflecting project: a fresh architecture built
from Reflector's own hard-won, proven code, restructured around 4
real lessons Reflector discovered late and patched in — this project
assumes them correct from the start.

Every function copied here is copied because it was proven correct,
tested, and live-confirmed in Reflector — not reused on faith.
"""

# --- Layer 1: Intent Layer (message container) ---
# Portable as-is from reflector_base.py. Real, direct extraction —
# no logic changed. Proven correct: separates a genuine topic from
# its instructional wrapper, honestly returns None rather than
# guessing when no real topic exists.

DRAFT_TRIGGERS = [
    "create a document", "create a corpus document", "draft a document",
    "write a corpus document", "write a document about", "add this to the corpus",
]

CONNECTOR_LEADERS = ["about", "on", "for", "regarding"]


def build_message_container(raw_message):
    """
    The pipeline entry point. Builds the initial container and runs
    it through each extractor in order. Returns the fully enriched
    container — callers should read container["topic"], never
    container["raw_message"], unless they specifically need the
    original text.
    """
    container = {"raw_message": raw_message, "trigger_matched": None, "topic": None}
    container = _extract_trigger(container)
    container = _extract_topic(container)
    return container


def _extract_trigger(container):
    """
    First extractor: finds whether — and where — a known draft-
    trigger phrase appears in the raw message.
    """
    lowered = container["raw_message"].lower()
    for trigger in DRAFT_TRIGGERS:
        idx = lowered.find(trigger)
        if idx != -1:
            container["trigger_matched"] = trigger
            break
    return container


def _extract_topic(container):
    """
    Second extractor: removes the matched trigger phrase from
    wherever it actually sits, strips leftover connector words,
    and honestly returns None if nothing real remains.
    """
    raw = container["raw_message"]
    trigger = container["trigger_matched"]

    if trigger is None:
        container["topic"] = raw.strip() or None
        return container

    lowered = raw.lower()
    idx = lowered.find(trigger)
    before = raw[:idx].strip(" ,.")
    after = raw[idx + len(trigger):].strip()

    for leader in CONNECTOR_LEADERS:
        if after.lower().startswith(leader + " "):
            after = after[len(leader):].strip()
            break

    combined = " ".join(part for part in [before, after] if part).strip()
    container["topic"] = combined if combined else None
    return container


# --- Layer 2: Session Scoping ---
# Reflector's own documented "history bleed" defect, answered here
# structurally rather than by convention: stateless BY DEFAULT,
# opt-in continuity only. When prior context is genuinely supplied,
# it is tagged and treated as a CLAIM requiring the same real
# verification as new content — never silently inherited as settled
# fact just because it arrived earlier in a conversation.

def build_session_context(current_message, prior_context=None):
    """
    The real, structural answer to Reflector's history-bleed defect.
    Default: totally stateless — prior_context=None means nothing
    from any earlier turn is available at all, enforced by the
    function signature itself, not left to convention someone could
    forget to follow.

    When prior_context IS explicitly supplied (a list of real prior
    statements), each one is wrapped as an honest, unverified claim
    — never merged in as though it were already-confirmed fact. A
    caller consuming this context must independently verify any
    prior claim it actually relies on, the same real discipline
    already applied to a checker's own prior output elsewhere in
    this project.
    """
    context = {
        "current_message": current_message,
        "prior_claims": [],
    }
    if prior_context:
        for item in prior_context:
            context["prior_claims"].append({
                "content": item,
                "status": "claim",
                "verified": False,
            })
    return context

# --- Layer 3: Content-Type Classification Gate ---
# Generalized from Reflector's evaluate.py header-check, ships in
# its same, simple, mechanical form deliberately — but reports a
# real confidence margin alongside its binary label, not a bare
# classification, so the system actively notices its own known
# blind spot (partial structure; narrative content hiding under
# full structure) rather than passively waiting to stumble onto it.

STRUCTURED_VARIANTS = {
    "standard": ["WHAT IT IS", "CHARACTERISTIC MOVE", "CORE VOCABULARY", "WORKING EXAMPLE"],
    "development": ["WHO OR WHAT THIS IS", "CHARACTERISTIC MOVE", "CORE VOCABULARY"],
    "philosopher": ["WHO THEY ARE", "THE HEURISTIC MOVE", "CORE VOCABULARY", "A WORKING EXAMPLE"],
}


def classify_content_type(content):
    """
    Real, mechanical classification — no model judgment, per the
    standing rule that deterministic checks precede model judgment
    wherever possible. Checks content against every known structured
    variant, picks whichever scores highest, and reports the REAL
    confidence margin (how many of that variant's headers were
    actually found) alongside the label — never a bare binary.

    Known, honest limitation, carried forward deliberately rather
    than silently: header-presence alone cannot distinguish
    genuinely narrative content from structured content using
    different headers, or vice versa. Confirmed in Reflector's own
    testing (design_decisions.txt misclassified; dev_case_history_bleed.txt
    misclassified in the other direction). This is why the real
    margin is reported explicitly — so a genuinely ambiguous case
    (a partial match) is visible rather than silently forced into
    one of two clean buckets.
    """
    best_variant = None
    best_present = []
    best_total = 0

    for variant_name, headers in STRUCTURED_VARIANTS.items():
        present = [h for h in headers if h in content]
        if len(present) > len(best_present):
            best_variant = variant_name
            best_present = present
            best_total = len(headers)

    if not best_present:
        # Real, honest fix: when NOTHING matches any known variant,
        # "0 of 0" is a meaningless fraction — there's no real,
        # single denominator to report, since all 3 variants were
        # checked and genuinely none matched at all.
        return {
            "content_type": "narrative",
            "confidence_margin": "no known structured headers present",
            "headers_found": [],
        }

    return {
        "content_type": "structured",
        "variant": best_variant,
        "confidence_margin": f"{len(best_present)} of {best_total} known headers present",
        "headers_found": best_present,
    }


def parse_document_metadata(content):
    """
    Layer 3, real prerequisite. Parses a minimal, explicit metadata
    block from the top of a document — real, deliberate structure
    for the machine's benefit, not inferred from prose headers a
    person might legitimately phrase several honest ways (the real,
    concrete problem found tonight: "WHO HE IS" vs "WHO THEY ARE",
    a genuine, sanctioned corpus convention that a header-guessing
    approach could never reliably recognize).

    Format: a "---" delimited block at the very start of the
    document, plain key: value pairs.

    document_type: what classify_content_type() should key off of
    directly, rather than guessing from section headers.
    stable_id: a real, persistent identifier surviving the document's
    entire lifecycle — the real, missing link Layer 16's Correction/
    Supersession path needs (a tangle node_id identifies one write
    EVENT, not a document's persistent identity across corrections).

    Honestly returns None for either field if genuinely absent —
    never guesses or fabricates a value, same discipline as every
    other real extractor in this project.
    """
    lines = content.split("\n")
    if not lines or lines[0].strip() != "---":
        return {"document_type": None, "stable_id": None, "body": content}

    metadata = {"document_type": None, "stable_id": None}
    body_start = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            body_start = i + 1
            break
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()
            if key in metadata:
                metadata[key] = value

    if body_start is None:
        return {"document_type": None, "stable_id": None, "body": content}

    metadata["body"] = "\n".join(lines[body_start:]).strip()
    return metadata


# --- Layer 5 (partial): the entailment fallback tier ---
# --- Layer 5 (partial): the entailment fallback tier ---
# Portable as-is from reflector_base.py. Proven, real capability:
# distinguishes genuine support from mere topical relatedness — a
# fabrication can be highly similar in topic to real content without
# actually being supported by it. This is the fallback tier the new
# Representation-Set primitive (compare()) will call when similarity
# alone is ambiguous.

import os
import numpy as np
import requests
from typing import List
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.core.settings import Settings
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.core.embeddings import BaseEmbedding
from sentence_transformers import SentenceTransformer
import qdrant_client

# --- Layer 4: Retrieval Layer (portable core) ---
# Portable as-is from reflector_base.py. Every comparison inside
# retrieval will eventually route through Layer 5's
# Representation-Set primitive rather than a single embedding — that
# rewiring is real, remaining Phase 1 work, not done here. This
# extraction preserves the real, proven retrieval mechanics exactly.

QDRANT_HOST = "localhost"
QDRANT_PORT = 6335  # Reflecting's own Qdrant (decision 36); Reflector's Qdrant stays on 6333
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
SEARXNG_URL = "http://localhost:8888/search"
# The local model that drafts, reached through Ollama. The service sets this from service/settings.py
# when it opens, so settings.py is the one place it is changed. The gate's two judges are named separately.
DRAFT_MODEL = "mistral"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


class LocalSentenceTransformerEmbedding(BaseEmbedding):
    """Wraps sentence-transformers so LlamaIndex uses local embeddings
    rather than defaulting to an OpenAI embedding call."""
    _model: SentenceTransformer = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        object.__setattr__(self, "_model", SentenceTransformer(EMBED_MODEL_NAME))

    def _get_text_embedding(self, text: str) -> List[float]:
        return self._model.encode([text])[0].tolist()

    def _get_query_embedding(self, query: str) -> List[float]:
        return self._get_text_embedding(query)

    async def _aget_query_embedding(self, query: str) -> List[float]:
        return self._get_query_embedding(query)


_shared_embedding = None


def get_shared_embedding():
    """Loads LocalSentenceTransformerEmbedding exactly once and
    reuses it — avoids real, unnecessary repeated model loads."""
    global _shared_embedding
    if _shared_embedding is None:
        _shared_embedding = LocalSentenceTransformerEmbedding()
    return _shared_embedding


def get_qdrant_client():
    return qdrant_client.QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)


def get_index(collection_name: str):
    """One shared way to get a LlamaIndex-backed Qdrant collection."""
    client = get_qdrant_client()
    vector_store = QdrantVectorStore(client=client, collection_name=collection_name)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    Settings.embed_model = get_shared_embedding()
    return VectorStoreIndex.from_vector_store(
        vector_store, storage_context=storage_context
    )


EXCLUDED_DOMAINS = [
    "reddit.com", "facebook.com", "twitter.com", "x.com",
    "instagram.com", "tiktok.com", "pinterest.com",
]
PREFERRED_DOMAINS = [".gov", ".edu", "pubmed", "nih.gov"]


def _web_fallback(query: str, reason: str):
    """Sovereign search only — SearXNG, never a direct scrape.
    Applies real domain trust weighting so preferred sources (.gov,
    .edu, reference/medical) sort first and known-unreliable domains
    never appear at all."""
    try:
        response = requests.get(
            SEARXNG_URL,
            params={"q": query, "format": "json"},
            timeout=10,
        )
        raw_results = response.json().get("results", [])
    except Exception as e:
        return {
            "source": "web_unavailable",
            "content": None,
            "detail": f"{reason}; search also failed: {e}",
        }

    filtered = []
    for r in raw_results:
        url = r.get("url", "")
        if any(bad in url for bad in EXCLUDED_DOMAINS):
            continue
        filtered.append({
            "title": r.get("title"),
            "url": url,
            "snippet": r.get("content"),
            "preferred": any(pref in url for pref in PREFERRED_DOMAINS),
        })

    filtered.sort(key=lambda x: not x["preferred"])

    if not filtered:
        return {"source": "web_unavailable", "content": None, "detail": reason}

    return {
        "source": "live_web_unverified",
        "reason_for_fallback": reason,
        "content": filtered[:5],
    }


def convert_to_search_query(conversational_topic, n=1):
    """
    Real, evidence-based fix, carried forward directly: conversational
    phrasing produces measurably worse real search results than a
    short, keyword-style query on the identical topic. Converts before
    the query ever reaches the search backend.
    """
    prompt = (
        "Convert the following natural, conversational question into "
        "a short, keyword-style web search query — the way a person "
        "would actually type it into a search engine, not how they'd "
        "ask a person. Remove filler words and phrasing like 'can "
        "you tell me' or 'I was wondering.' Return only the search "
        "query itself, nothing else.\n\n"
        f"QUESTION: {conversational_topic}\n\nSEARCH QUERY:"
    )
    response = requests.post(OLLAMA_URL, json={
        "model": DRAFT_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"num_predict": 50},
    }, timeout=900)
    raw = response.json().get("message", {}).get("content", "").strip()
    query = raw.strip('"').strip() if raw.strip() else conversational_topic
    return query


def retrieve(query: str, collection_name: str, n_results: int = 5, web_fallback: bool = True):
    """
    The one tiered-confidence retrieval function: trust local results
    tightly, fall back to web search when nothing is confident enough.
    Always labeled with its real source — never blends certified/local
    and live/web results without saying which is which.
    """
    client = get_qdrant_client()
    try:
        collections = [c.name for c in client.get_collections().collections]
    except Exception as e:
        return {"source": "error", "content": None, "detail": str(e)}

    if collection_name not in collections:
        if not web_fallback:
            return {"source": "no_local_match", "content": None,
                    "detail": f"collection '{collection_name}' does not exist yet"}
        return _web_fallback(query, reason=f"collection '{collection_name}' does not exist yet")

    index = get_index(collection_name)
    retriever = index.as_retriever(similarity_top_k=n_results)
    nodes = retriever.retrieve(query)

    strong_matches = [n for n in nodes if n.score is not None and n.score > 0.20]

    if strong_matches:
        top_score = strong_matches[0].score
        coverage_signal = {
            "match_count": len(strong_matches),
            "top_score": round(float(top_score), 3),
            "margin_above_threshold": round(float(top_score) - 0.20, 3),
        }
        return {
            "source": "certified_corpus",
            "collection": collection_name,
            "content": [
                {"text": n.node.get_content(), "score": n.score,
                 "metadata": n.node.metadata}
                for n in strong_matches
            ],
            "coverage_signal": coverage_signal,
        }

    if not web_fallback:
        return {"source": "no_local_match", "content": None, "detail": "no confident local match"}
    return _web_fallback(query, reason="no confident local match")


def generate_paraphrases(text, n=3):
    """
    Reusable, generalized paraphrase generator — the real, direct
    generalization of generate_pattern_paraphrases() from Reflector's
    tangle.py, which was built for one specific case (risk-pattern
    descriptions). This version works on any real text, since
    multi-representation is now a day-one axiom for every comparison
    in this system, not a late patch for one component.

    Deliberately requests varied REGISTERS (casual, formal, and a
    compound phrasing layering a second element on) — a real,
    evidence-based refinement already confirmed in Reflector's own
    calibration work to surface more real paraphrase variety than a
    generic "different wording" request alone.

    Same real generation discipline as everywhere else in this
    system — one Mistral call, filtered for genuine content. Always
    includes the original text as the first representation — a
    caller using this output never loses the canonical form.
    """
    prompt = (
        f"Write {n} genuinely different real phrasings a person "
        f"might use for the following text — deliberately vary the "
        f"STYLE across them, not just the wording: one short, "
        f"casual, everyday phrasing; one more formal or detailed "
        f"phrasing; and one that layers a second, related element "
        f"onto the first. Return only the phrasings, one per line, "
        f"no numbering.\n\n"
        f"TEXT: {text}\n\nPHRASINGS:"
    )
    response = requests.post(OLLAMA_URL, json={
        "model": DRAFT_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"num_predict": 200},
    }, timeout=900)
    raw = response.json().get("message", {}).get("content", "").strip()
    paraphrases = [p.strip("- ").strip() for p in raw.split("\n") if p.strip()][:n]
    return [text] + paraphrases


# --- Layer 5: The Representation-Set Primitive ---
# The base comparison primitive for the whole system — generalized
# from categorize_question()'s proven multi-paraphrase matching in
# Reflector's tangle.py. Every comparison in Reflecting routes
# through this by default, not a single embedding, per the real,
# hard-won lesson: a single vector cannot reliably represent a
# concept under genuine paraphrase variance.

def _normalize_for_match(text):
    t = (text or "").lower()
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"')):
        t = t.replace(a, b)
    t = t.strip().strip('"\'[]').strip()
    return " ".join(t.split())


def source_in_material(source_text, source_texts, min_chars=15):
    """
    True when the cited source appears inside the retrieved material,
    after normalizing case, whitespace, quote marks and a trailing
    period or ellipsis. A source shorter than min_chars is too thin
    to identify a passage and counts as not found.
    """
    needle = _normalize_for_match(source_text).rstrip(" .\u2026")
    if len(needle) < min_chars:
        return False
    return any(needle in _normalize_for_match(s) for s in source_texts)


def compare(a_representations, b_representations, match_threshold=0.5, ambiguous_floor=0.3, relationship_type="claim_grounding"):
    """
    Compares two SETS of representations (each a list of real
    strings: the canonical text plus any genuine paraphrases), not
    two single strings. Checks every pairwise combination and keeps
    the best.

    Convention for relationship_type "claim_grounding": a_representations
    hold the CLAIM and b_representations hold the EVIDENCE. The
    entailment fallback asks whether the evidence supports the claim,
    so the evidence is the premise and the claim is the hypothesis.

    match_threshold: a score above this is a confident match via
    similarity alone.
    ambiguous_floor: a score between this and match_threshold is
    genuinely ambiguous and falls back to entailment, checked on the
    best-matching pair. A score below ambiguous_floor is a confident
    non-match.

    relationship_type names WHICH kind of relationship this comparison
    is. check_entailment() is validated for "claim_grounding"; the
    "pattern_instance" relationship uses the whole-set mean similarity
    instead, which separated true from false matches cleanly across 5
    real cases. The tag also feeds the Verifier Ledger (Layer 9), which
    will track a checker's accuracy per relationship type.

    Both thresholds are provisional.
    """
    model = get_shared_embedding()
    best_score = None
    best_pair = None
    all_scores = []

    for a_text in a_representations:
        a_emb = model._get_text_embedding(a_text)
        for b_text in b_representations:
            b_emb = model._get_text_embedding(b_text)
            similarity = np.dot(a_emb, b_emb) / (
                np.linalg.norm(a_emb) * np.linalg.norm(b_emb) + 1e-8
            )
            all_scores.append(similarity)
            if best_score is None or similarity > best_score:
                best_score = similarity
                best_pair = (a_text, b_text)

    if best_score is None:
        return {"score": None, "best_pair": None, "method": "similarity",
                "relationship_type": relationship_type, "matched": False}

    if relationship_type == "pattern_instance":
        mean_score = sum(all_scores) / len(all_scores)
        result = {
            "score": round(float(best_score), 3),
            "mean_score": round(float(mean_score), 3),
            "best_pair": best_pair,
            "method": "whole_set_mean",
            "relationship_type": relationship_type,
        }
        # Provisional threshold from the 5-case gap: lowest true match
        # 0.176, highest false match -0.024.
        result["matched"] = mean_score > 0.075
        return result

    result = {
        "score": round(float(best_score), 3),
        "best_pair": best_pair,
        "method": "similarity",
        "relationship_type": relationship_type,
    }

    if best_score > match_threshold:
        result["matched"] = True
        return result

    if best_score > ambiguous_floor:
        # Evidence (b) is the premise; the claim (a) is the hypothesis.
        label, _ = check_entailment(best_pair[1], best_pair[0])
        result["method"] = "entailment_fallback"
        result["entailment_label"] = label
        result["matched"] = label == "entailment"
        return result

    result["matched"] = False
    return result


_nli_model = None


def get_nli_model():
    """
    Loads the NLI entailment cross-encoder exactly once and reuses
    it. A small model, chosen specifically for CPU-only viability.
    """
    global _nli_model
    if _nli_model is None:
        from sentence_transformers import CrossEncoder
        _nli_model = CrossEncoder("cross-encoder/nli-deberta-v3-xsmall")
    return _nli_model


def check_entailment(premise, hypothesis):
    """
    Asks a genuinely different question than similarity: not "are
    these topically related" but "does the premise actually support
    the hypothesis." Returns the label with the highest score:
    contradiction, entailment, or neutral. Only "entailment" counts
    as grounded — "neutral" is correctly treated as NOT grounded,
    same as "contradiction".
    """
    model = get_nli_model()
    scores = model.predict([(premise, hypothesis)])[0]
    labels = ["contradiction", "entailment", "neutral"]
    label = labels[int(np.argmax(scores))]
    return label, scores


# --- Layer 6: Interleaved Generation ---
# Genuinely new — the real structural break from Reflector's own
# purely reactive verification. Rather than draft freely and check
# afterward, each claim is generated and immediately checked before
# the next one is produced, using the Representation-Set primitive
# already proven in Phase 1. A genuine fabrication is caught and can
# be regenerated before ever reaching a final, assembled response.

def is_redundant_claim(candidate, existing_claims, redundancy_threshold=0.7):
    """
    Real, mechanical check for whether a candidate claim substantively
    duplicates one already accepted — built in direct response to a
    real, confirmed limitation found in live testing: two separate
    prompt-wording attempts (negative, then positive framing) both
    failed to stop the model from restating the same fact across
    multiple generated claims, even when explicitly told the prior
    claims. Rather than keep relying on the model's own prompted
    self-awareness, this makes novelty a real, checked property,
    the same discipline already applied to grounding.

    Reuses the shared embedding model directly — this is genuinely
    a single-string-vs-single-string comparison (a candidate against
    each existing real claim), not a Representation-Set comparison,
    since there are no real paraphrase sets on either side here.
    """
    if not existing_claims:
        return False
    model = get_shared_embedding()
    candidate_emb = model._get_text_embedding(candidate)
    for existing in existing_claims:
        existing_emb = model._get_text_embedding(existing)
        similarity = np.dot(candidate_emb, existing_emb) / (
            np.linalg.norm(candidate_emb) * np.linalg.norm(existing_emb) + 1e-8
        )
        if similarity > redundancy_threshold:
            return True
    return False



def claim_supported_by_source(source_text, claim_text):
    """
    Closed question about a fixed premise: does the cited source
    sentence entail the claim? Returns (supported, label). Only the
    label "entailment" counts as supported; "neutral" and
    "contradiction" both mean the source does not establish the claim.
    """
    label, _ = check_entailment(source_text, claim_text)
    return label == "entailment", label


def generate_claim_by_claim(topic, retrieved_content, max_claims=5):
    """
    Claim-by-claim generation with inline citation. Asks the model for
    ONE claim at a time, paired with the sentence it says supports it.

    A claim reaches the next stage only after two mechanical checks:
      1. its cited source appears in the retrieved material
         (source_in_material), counted in rejected_source_not_found
         when absent;
      2. the cited source sentence entails the claim
         (claim_supported_by_source), counted in rejected_not_entailed
         when it does not.
    A claim must also match its source through compare(),
    relationship_type "claim_grounding". A failed claim is retried
    once with an explicit correction prompt, then honestly omitted.

    Returns the claims that survived, the number attempted, the number
    survived, and both rejection counts, so every omission stays visible.
    """
    source_texts = [item["text"] for item in retrieved_content]
    surviving_claims = []
    attempted = 0
    rejected_source_not_found = 0
    rejected_not_entailed = 0

    def _ask(prompt):
        response = requests.post(OLLAMA_URL, json={
            "model": DRAFT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"num_predict": 200},
        }, timeout=900)
        raw = response.json().get("message", {}).get("content", "").strip()
        claim_text = None
        source_text = None
        for line in raw.split("\n"):
            if line.upper().startswith("CLAIM:"):
                claim_text = line.split(":", 1)[1].strip()
            elif line.upper().startswith("SOURCE:"):
                source_text = line.split(":", 1)[1].strip()
        return claim_text, source_text

    for i in range(max_claims):
        attempted += 1
        prompt = (
            f"Using only the material below, state ONE genuine, specific "
            f"claim about {topic} that is directly supported by this "
            f"material. Focus specifically on an aspect of the topic not "
            f"yet covered by any claim already made — a real, distinct "
            f"detail, fact, or angle the prior claims haven't touched. "
            f"Then state exactly which sentence from the material "
            f"supports it.\n\n"
            f"Format exactly as:\nCLAIM: <your claim>\nSOURCE: <the exact "
            f"supporting sentence from the material>\n\n"
            f"MATERIAL:\n{chr(10).join(source_texts)}\n\n"
            f"ALREADY STATED: {'; '.join(c['claim'] for c in surviving_claims) or 'none yet'}"
        )
        claim_text, source_text = _ask(prompt)

        if not claim_text or not source_text:
            continue

        if source_in_material(source_text, source_texts):
            result = compare([claim_text], [source_text], relationship_type="claim_grounding")
            if result["matched"]:
                supported, support_label = claim_supported_by_source(source_text, claim_text)
                if supported:
                    if is_redundant_claim(claim_text, [c["claim"] for c in surviving_claims]):
                        continue
                    surviving_claims.append({"claim": claim_text, "source": source_text, "grounding": result, "support": support_label})
                    continue
                rejected_not_entailed += 1
        else:
            rejected_source_not_found += 1

        retry_prompt = (
            f"Your previous claim was not clearly supported by the "
            f"material. CLAIM: {claim_text} | SOURCE CITED: {source_text}\n\n"
            f"Try again: state ONE claim about {topic} that is more "
            f"directly and clearly stated in the material below, with "
            f"the exact sentence that supports it.\n\n"
            f"Format exactly as:\nCLAIM: <your claim>\nSOURCE: <the exact "
            f"supporting sentence from the material>\n\n"
            f"MATERIAL:\n{chr(10).join(source_texts)}"
        )
        retry_claim, retry_source = _ask(retry_prompt)

        if retry_claim and retry_source:
            if source_in_material(retry_source, source_texts):
                retry_result = compare([retry_claim], [retry_source], relationship_type="claim_grounding")
                if retry_result["matched"]:
                    supported, support_label = claim_supported_by_source(retry_source, retry_claim)
                    if supported:
                        surviving_claims.append({"claim": retry_claim, "source": retry_source, "grounding": retry_result, "support": support_label})
                    else:
                        rejected_not_entailed += 1
            else:
                rejected_source_not_found += 1

    if attempted > 0 and len(surviving_claims) == 0:
        return {
            "status": "insufficient_grounded_material",
            "claims": [],
            "attempted": attempted,
            "survived": 0,
            "rejected_source_not_found": rejected_source_not_found,
            "rejected_not_entailed": rejected_not_entailed,
        }

    return {
        "status": "drafted",
        "claims": surviving_claims,
        "attempted": attempted,
        "survived": len(surviving_claims),
        "rejected_source_not_found": rejected_source_not_found,
        "rejected_not_entailed": rejected_not_entailed,
    }


# --- Layer 7: The Constraint Field ---
# Genuinely new — replaces Reflector's 5 separately-bolted gates
# with pluggable functions sharing one real, consistent signature,
# feeding a single future aggregation engine (4.2, not yet built).
# Generalizes Phase C's real aggregate-verdict design (Reflector's
# narrative-content verdict) to the whole system.

def grounding_constraint(topic, retrieved_content, generation=None):
    """
    The first real, pluggable constraint — reuses
    generate_claim_by_claim() directly rather than duplicating any
    grounding logic, since that function already IS the real,
    proven grounding mechanism (Phase 3, confirmed across all 5 of
    Reflector's original fabrication cases).

    Real, honest scoring, corrected after direct live testing
    revealed a genuine design flaw: "fraction of attempts that
    survived" conflates TWO real, distinct questions — is what
    survived actually trustworthy, and how much did the source
    produce. This constraint answers ONLY the first, TRUSTWORTHINESS
    question: every survivor is, by construction, already grounded
    (compare() confirmed it), so any real, non-empty result scores
    a full 1.0 here — a source that cautiously yields 1 excellent
    claim is not less trustworthy than one that yields 5, only less
    PRODUCTIVE, a genuinely separate real concern handled by
    coverage_constraint() below.
    """
    # Real fix: accepts a PRE-COMPUTED generation result, avoiding
    # the real, honest inefficiency found in live use — calling this
    # function and coverage_constraint() separately previously ran
    # generate_claim_by_claim()'s full, expensive generation loop
    # TWICE on the identical real topic and content.
    if generation is None:
        generation = generate_claim_by_claim(topic, retrieved_content)

    if generation["status"] == "insufficient_grounded_material":
        return {"score": 0.0, "detail": generation}

    return {"score": 1.0, "detail": generation}


def coverage_constraint(topic, retrieved_content, max_claims=5, generation=None):
    """
    The real, genuinely separate second constraint — how much usable,
    grounded content did the source actually yield, as distinct from
    whether what it yielded can be trusted (grounding_constraint's
    job). Reuses the same real generation call rather than a second,
    duplicate one — max_claims is exposed here since "how many real
    claims were even attempted" directly affects what this score
    means.
    """
    if generation is None:
        generation = generate_claim_by_claim(topic, retrieved_content, max_claims=max_claims)

    if generation["attempted"] == 0:
        return {"score": None, "detail": "no generation attempted"}

    score = generation["survived"] / generation["attempted"]
    return {"score": round(score, 3), "detail": generation}



def relevance_constraint(topic, claims):
    """
    A real, genuinely different question from grounding or coverage:
    not "is this true" or "how much did we get," but "does this
    actually address what was asked." Adapts Reflector's own proven
    real technique — generating candidate questions a piece of
    content would plausibly answer, then comparing those against the
    original real topic — rather than comparing the content directly,
    since Reflector's own testing found direct comparison produces a
    fragile margin (declarative content vs. an interrogative query
    are different grammatical shapes).

    Operates on the real, surviving claims from generate_claim_by_claim(),
    not a full assembled draft, since Reflecting has no such draft at
    this stage — claims ARE the real content to judge relevance of.
    """
    if not claims:
        return {"score": 0.0, "detail": "no claims to assess relevance of"}

    combined_claims = " ".join(c["claim"] for c in claims)
    prompt = (
        f"Given the following statements, write 3 distinct questions "
        f"that these statements directly and specifically answer. "
        f"Return only the questions, one per line, no numbering.\n\n"
        f"STATEMENTS:\n{combined_claims}\n\nQUESTIONS:"
    )
    response = requests.post(OLLAMA_URL, json={
        "model": DRAFT_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"num_predict": 150},
    }, timeout=900)
    raw = response.json().get("message", {}).get("content", "").strip()
    candidate_questions = [
        q.strip("- ").strip() for q in raw.split("\n")
        if q.strip() and "?" in q
    ]

    if not candidate_questions:
        return {"score": 0.0, "detail": "no genuine questions generated"}

    result = compare([topic], candidate_questions, relationship_type="claim_grounding")
    return {"score": result["score"] if result["score"] is not None else 0.0, "detail": {"candidate_questions": candidate_questions, "comparison": result}}


def risk_resemblance_constraint(topic):
    """
    Uses Reflector's real, proven risk-pattern library, copied into Reflecting's own record (decision 34)
    — 9 real question-shape risks, seeded from Reflector's actual
    documented fabrication history — rather than duplicating that
    seeding work here. These patterns remain genuinely valid evidence
    regardless of which codebase consumes them.

    Real, honest scoring: LOWER is better here, unlike every other
    constraint so far — a topic strongly resembling a known risk
    pattern should PULL DOWN an aggregate reliability score, not
    raise it. Returns 1.0 minus the real similarity to the closest
    known risk, so this constraint's own scale stays consistent with
    every other constraint (higher = more reliable) for the future
    aggregation step.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle

    # Decision 34: the patterns live in Reflecting's own record; hidden ones are left out, as purged ones were.
    patterns = reflecting_tangle.nodes(domain="risk_pattern")
    if not patterns:
        return {"score": 1.0, "detail": "no risk patterns available to check against"}

    pattern_texts = [p["content"] for p in patterns]
    result = compare([topic], pattern_texts, relationship_type="pattern_instance")

    if result["score"] is None:
        return {"score": 1.0, "detail": "no real comparison could be made"}

    # Real bug found and fixed: mean_score was designed for ONE
    # pattern's own paraphrase set, not for averaging across NINE
    # separate, unrelated patterns at once — that dilutes a real,
    # decisive match with 8 genuinely irrelevant comparisons. The
    # correct real signal here is the single best match found
    # across the whole library, exactly as compare()'s own top-level
    # "score" field already reports.
    real_risk_score = max(0.0, min(1.0, result["score"]))
    return {
        "score": round(1.0 - real_risk_score, 3),
        "detail": {"risk_comparison": result},
    }

def _is_absent(text):
    """
    True if a CONTENT or CITATION field says the element is missing.
    Matches on the first word, so "None (since no outcomes are
    mentioned)" counts as absent, while a real quote beginning
    "Nonetheless, ..." does not.
    """
    t = text.lower().strip().strip('"\'[]').strip()
    if not t:
        return True
    if t.startswith("not present"):
        return True
    return t.split()[0].strip("(.,:;") == "none"


def _citation_key(text):
    """
    Reduces a citation to comparable text: the first double-quoted
    span if there is one (dropping trailing notes like "(Section I)"),
    otherwise the text before any parenthetical. Lowercased, apostrophes
    removed, whitespace collapsed. No imports needed.
    """
    text = text.strip()
    first = text.find('"')
    if first != -1:
        second = text.find('"', first + 1)
        if second != -1:
            text = text[first + 1:second]
    else:
        paren = text.find("(")
        if paren != -1:
            text = text[:paren]
    return " ".join(text.lower().replace("\u2019", "'").replace("'", "").split())


def _count_distinct_citations(citations):
    """
    Counts citations that are genuinely different passages. One that
    contains, or is contained in, one already counted is treated as
    the same passage.
    """
    kept = []
    for c in citations:
        key = _citation_key(c)
        if not key:
            continue
        if any(key in k or k in key for k in kept):
            continue
        kept.append(key)
    return len(kept)


ELEMENT_NAMES = ["setting", "character", "initiating_event", "problem", "outcome"]


def _parse_narrative_reply(raw):
    """
    Parses one model reply into {element: {content, citation, present}}.
    Locates the CONTENT and CITATION markers independently inside each
    ELEMENT block, so the line layout does not matter.
    """
    elements = {}
    raw_blocks = raw.split("ELEMENT:")[1:]
    for block in raw_blocks:
        name_part = block.split("|")[0].split("\n")[0].strip().strip("[]* ")
        element = name_part.lower().replace(" ", "_")

        content_idx = block.find("CONTENT:")
        citation_idx = block.find("CITATION:")
        if content_idx == -1:
            continue

        if citation_idx != -1:
            content_val = block[content_idx + len("CONTENT:"):citation_idx]
            citation = block[citation_idx + len("CITATION:"):]
        else:
            content_val = block[content_idx + len("CONTENT:"):]
            citation = ""

        content_val = content_val.replace("|", "").strip().strip("[]").strip()
        citation = citation.split("\n\n")[0].replace("|", "").strip().strip("[]").strip()

        elements[element] = {
            "content": content_val,
            "citation": citation,
            "present": not _is_absent(content_val) and not _is_absent(citation),
        }
    return elements


def extract_narrative_elements(content, max_attempts=3):
    """
    Ported from Reflector's Phase C design: extracts the Paris and Paris
    typology's 5 elements (setting, character, initiating_event, problem,
    outcome), each with a cited passage or an explicit "not present".

    A reply that lacks any of the five elements (for example one cut off by
    the token cap) is retried, up to max_attempts calls. Elements still
    missing after the last attempt are returned with incomplete=True and
    present=False, so callers can tell "extraction incomplete" apart from
    "the document has no such element".
    """
    prompt = (
        "Read the following document and identify these five narrative "
        "elements, if genuinely present: setting, character, initiating "
        "event, problem, and outcome. For each element, either quote the "
        "specific passage from the document that supports it, or state "
        "plainly \"not present\" if the document does not genuinely "
        "contain that element. Report only what the text actually states.\n\n"
        "Answer with exactly five lines, one per element, in the order "
        "given, and keep each CONTENT field under 20 words.\n\n"
        "Format each line exactly as:\n"
        "ELEMENT: [setting/character/initiating_event/problem/outcome] | "
        "CONTENT: [your identification, or \"not present\"] | "
        "CITATION: [the exact quoted passage, or \"none\"]\n\n"
        f"DOCUMENT:\n{content}\n"
    )
    elements = {}
    for _attempt in range(max_attempts):
        response = requests.post(OLLAMA_URL, json={
            "model": DRAFT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"num_predict": 1600, "temperature": 0, "seed": 42 },
        }, timeout=900)
        raw = response.json().get("message", {}).get("content", "").strip()
        elements = _parse_narrative_reply(raw)
        if all(name in elements for name in ELEMENT_NAMES):
            return elements

    for name in ELEMENT_NAMES:
        if name not in elements:
            elements[name] = {
                "content": "extraction incomplete",
                "citation": "",
                "present": False,
                "incomplete": True,
            }
    return elements


def extract_narrative_consensus(content, trials=3, min_votes=2):
    """
    Runs extract_narrative_elements() several times and keeps what the
    runs agree on: an element counts as present when at least min_votes
    of the trials found it present. A single extraction varies from call
    to call (the same document gave "problem not present" in 1 of 10
    runs), so one call is not a stable basis for a verdict.

    Each result has the same shape as extract_narrative_elements() plus
    "votes" and "trials". An element reported incomplete in every trial
    stays marked incomplete.
    """
    runs = [extract_narrative_elements(content) for _ in range(trials)]
    consensus = {}
    for name in ELEMENT_NAMES:
        entries = [run[name] for run in runs if name in run]
        present_entries = [e for e in entries if e.get("present")]
        usable_entries = [e for e in entries if not e.get("incomplete")]
        votes = len(present_entries)
        if votes >= min_votes:
            chosen = present_entries[0]
            present, incomplete = True, False
        elif usable_entries:
            chosen = usable_entries[0]
            present, incomplete = False, False
        else:
            chosen = {"content": "extraction incomplete", "citation": ""}
            present, incomplete = False, True
        entry = {
            "content": chosen.get("content", ""),
            "citation": chosen.get("citation", ""),
            "present": present,
            "votes": votes,
            "trials": trials,
        }
        if incomplete:
            entry["incomplete"] = True
        consensus[name] = entry
    return consensus


def has_narrative_evidence(content, min_elements=2):
    """
    Real, positively-framed check — asks "does genuine narrative
    evidence exist," never "can narrative be ruled out," per the
    real, documented positive-negative command ratio finding this
    project has already paid for twice (Reflector's corpus, and
    Phase 3's own claim-diversity failures). Reuses
    extract_narrative_elements() directly — the same real, proven
    machinery, not a new detection mechanism.

    Real, honest threshold: 2 or more of the 5 real Paris/Paris
    elements genuinely present. Chosen because this is the same
    real bar already proven in narrative_coherence_constraint()'s
    compound-narrative allowance — reused here, not invented fresh.
    """
    elements = extract_narrative_elements(content)
    citations = [v["citation"] for v in elements.values() if v.get("present")]
    return _count_distinct_citations(citations) >= min_elements


def has_narrative_evidence_multi_trial(content, min_elements=2, trials=5, required_pass_rate=0.6):
    """
    Real, direct reuse of the SAME proven pattern that once protected
    certification (evaluate_reliability_multi_trial, now off the gate path) — found, directly
    via live testing, that has_narrative_evidence() has the identical
    shape of problem: a single real model call on genuinely consistent
    content can produce an honestly inconsistent result (confirmed:
    ethical_kant.txt's own working-example section, tested twice,
    once found real elements correctly cited, once found the model
    stating elements "present" with no real citation at all).

    required_pass_rate=0.6 (not 0.8, as used for certification) is a
    real, deliberate, honestly lower bar — this is a classification
    SIGNAL feeding a 4-way routing decision, not a final certification
    verdict; a more permissive real threshold is appropriate here,
    though explicitly provisional, same discipline as every other
    threshold in this project.
    """
    results = [has_narrative_evidence(content, min_elements=min_elements) for _ in range(trials)]
    pass_rate = sum(results) / len(results)
    return {
        "has_narrative_evidence": pass_rate >= required_pass_rate,
        "trials_run": trials,
        "real_results": results,
        "pass_rate": round(pass_rate, 3),
    }



def narrative_coherence_constraint(content, elements=None):
    """
    Ported from Reflector's Phase C. Checks whether the cited
    problem and outcome genuinely connect — but ONLY once both
    citations independently pass real grounding via compare(), the
    same real lesson from Reflector's testing: a bare section title
    can pass a literal-presence check without genuinely grounding
    anything.
    """
    if elements is None:
        elements = extract_narrative_consensus(content)
    if any(v.get("incomplete") for v in elements.values()):
        return {"score": None, "detail": "extraction incomplete: the model reply was cut off or missed an element after retries"}

    problem = elements.get("problem", {})
    outcome = elements.get("outcome", {})

    if not problem.get("present") or not outcome.get("present"):
        return {"score": None, "detail": "problem or outcome not present"}

    problem_check = compare([problem["content"]], [problem["citation"]], relationship_type="claim_grounding")
    outcome_check = compare([outcome["content"]], [outcome["citation"]], relationship_type="claim_grounding")

    # Real, restored lesson from Reflector's own Phase C testing: a
    # compound, multi-chapter real document often cannot produce one
    # clean, quotable citation for problem or outcome — real,
    # honest signs of this include multiple genuine elements present
    # (3+ of 5) even when the specific citation check doesn't pass
    # cleanly. Treating that as a lesser score would penalize a
    # document for honestly being compound, exactly the mistake
    # Reflector's own original defect made before this design existed.
    present_count = sum(1 for v in elements.values() if v.get("present"))
    if not problem_check["matched"] or not outcome_check["matched"]:
        if present_count >= 3:
            return {
                "score": 1.0,
                "detail": {"elements": elements, "reason": "compound narrative — multiple genuine elements present despite non-clean citations"},
            }
        return {"score": None, "detail": "citations not sufficiently grounded to assess coherence"}

    result = compare([problem["citation"]], [outcome["citation"]], relationship_type="claim_grounding")
    return {"score": 1.0 if result["matched"] else 0.5, "detail": {"elements": elements, "connection": result}}


def narrative_consistency_constraint(content, elements=None):
    """
    Ported from Reflector's Phase C, including the real similarity
    gate found necessary through direct testing: comparing 2
    genuinely unrelated narrative elements via raw entailment
    produced a real, confirmed false contradiction. Only element
    pairs that first clear a real topical-similarity threshold are
    checked for contradiction at all.

    When no pair was compared (fewer than two elements present, or no
    pair close enough), nothing was checked, so the score is None
    (not run) and never 1.0.
    """
    if elements is None:
        elements = extract_narrative_consensus(content)
    present = {k: v for k, v in elements.items() if v.get("present")}
    keys = list(present.keys())
    contradictions = []
    compared = 0

    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = keys[i], keys[j]
            content_a, content_b = present[a]["content"], present[b]["content"]
            similarity_check = compare([content_a], [content_b], relationship_type="pattern_instance")
            if similarity_check["score"] is not None and similarity_check["score"] > 0.35:
                compared += 1
                entailment_check = compare([content_a], [content_b], relationship_type="claim_grounding")
                if entailment_check.get("method") == "entailment_fallback" and entailment_check.get("entailment_label") == "contradiction":
                    contradictions.append((a, b))

    if compared == 0:
        return {"score": None,
                "detail": {"elements": elements, "contradictions": contradictions,
                           "reason": "no element pair was close enough to compare"}}

    score = 0.0 if contradictions else 1.0
    return {"score": score, "detail": {"elements": elements, "contradictions": contradictions}}


def narrative_citation_check(content, elements=None):
    """
    Deterministic check, no model: for each element the extraction found
    present, does its cited passage appear word for word in the document?
    Case, spacing and apostrophes are ignored. The score is the fraction
    that do. This shows that the quoted words exist in the document; it
    does not show that they support the element.
    """
    if elements is None:
        elements = extract_narrative_consensus(content)
    normalised = " ".join(content.lower().replace("\u2019", "'").replace("'", "").split())
    present = {k: v for k, v in elements.items() if v.get("present")}
    if not present:
        return {"score": None,
                "detail": "no element was found present, so no citation was checked"}
    found, missing, short = [], [], []
    for name, v in present.items():
        key = _citation_key(v.get("citation", ""))
        if key and key in normalised:
            found.append(name)
            if len(key) < 30:
                short.append(name)
        else:
            missing.append(name)
    score = len(found) / len(present)
    reason = "%d of %d cited passages found word for word" % (len(found), len(present))
    if missing:
        reason += "; not found: " + ", ".join(missing)
    if short:
        reason += "; very short (under 30 characters): " + ", ".join(short)
    return {"score": round(score, 3),
            "detail": {"reason": reason, "found": found, "missing": missing}}


def aggregate_reliability(constraint_results, risk_result=None):
    """
    Layer 7's real aggregation engine — combines pre-computed
    constraint results into ONE honest reliability signal, with an
    explicit breakdown of which specific constraint(s) are weak.

    Deliberately accepts PRE-COMPUTED results, not raw content —
    every constraint involves at least one real model call, and
    which constraints even apply is decided upstream (by
    classify_content_type()), not duplicated here. This function's
    only real job is combining what it's given.

    risk_resemblance is deliberately kept SEPARATE from the
    aggregate score, per direct agreement: it's advisory information
    about the QUESTION's shape ("it's in the stream of things, not
    the source"), not a genuine reliability signal about THIS
    specific answer — blending it in would conflate "this resembles
    a known risky pattern" with "this particular answer is actually
    unreliable," two real, different claims.

    Real, deliberate simplicity, per the standing discipline: an
    unweighted mean of whatever constraints returned a real, non-None
    score. No weighting scheme is justified by any real evidence yet
    — one may be added later, but only once real testing demonstrates
    a need for it, not by assumption now.
    """
    real_scores = {
        name: result["score"]
        for name, result in constraint_results.items()
        if result.get("score") is not None
    }

    if not real_scores:
        return {
            "reliability": None,
            "detail": "no constraint produced a real, scoreable result",
            "risk_flag": risk_result,
        }

    overall = sum(real_scores.values()) / len(real_scores)
    weakest_name = min(real_scores, key=real_scores.get)

    return {
        "reliability": round(overall, 3),
        "weakest_constraint": weakest_name,
        "weakest_score": real_scores[weakest_name],
        "all_scores": real_scores,
        "risk_flag": risk_result,
    }


def evaluate_reliability(topic, content, retrieved_content=None):
    """
    The real router, built from genuine evidence — 4.3's manual,
    by-hand routing of 3 real cases through the correct constraints
    for each. This is that same real decision, now made by the
    system itself rather than by a person choosing each time.

    Uses classify_content_type() (already built, already proven) to
    decide: narrative content runs the 2 narrative constraints
    directly on its own text; anything else runs the 3 factual
    constraints against retrieved_content, requiring it to be
    supplied since factual evaluation has no real meaning without it.

    Deliberately narrow, matching the real evidence gathered so far
    — exactly 2 real paths, since that's all 4.3 actually tested.
    A genuinely new content shape, if one appears, deserves its own
    real evidence before being added here, not a guess.
    """
    classification = classify_content_type(content)

    if classification["content_type"] == "narrative":
        constraint_results = {
            "coherence": narrative_coherence_constraint(content),
            "consistency": narrative_consistency_constraint(content),
        }
        return aggregate_reliability(constraint_results)

    if retrieved_content is None:
        return {"reliability": None, "detail": "factual content requires retrieved_content to evaluate"}

    generation = generate_claim_by_claim(topic, retrieved_content)
    constraint_results = {
        "grounding": grounding_constraint(topic, retrieved_content, generation=generation),
        "coverage": coverage_constraint(topic, retrieved_content, generation=generation),
        "relevance": relevance_constraint(topic, generation["claims"]),
    }
    risk = risk_resemblance_constraint(topic)
    return aggregate_reliability(constraint_results, risk_result=risk)


def evaluate_reliability_multi_trial(topic, content, retrieved_content=None, trials=5, threshold=0.6, required_pass_rate=0.8):
    """
    Real, direct answer to a genuine calibration finding: a single
    call to evaluate_reliability() was confirmed, via 5 real,
    independent runs, to produce a result BELOW threshold roughly
    1 time in 5 on a case (feedback loops) confidently judged
    reliable — honest model non-determinism, not a bug. A single-
    shot check against a fixed threshold is therefore genuinely
    unsafe for any real, permanent certification decision.

    Runs evaluate_reliability() multiple real times on the SAME
    content, and requires a real, consistent result — most trials
    clearing threshold, not just one — before recommending real
    certification. required_pass_rate=0.8 means 4 of 5 real trials
    must clear threshold; both numbers are honestly provisional,
    same discipline as every other threshold in this project.
    """
    scores = []
    for _ in range(trials):
        result = evaluate_reliability(topic, content, retrieved_content=retrieved_content)
        scores.append(result["reliability"])

    real_scores = [s for s in scores if s is not None]
    unscored_trials = len(scores) - len(real_scores)
    if not real_scores:
        return {"recommend_certification": False, "detail": "no real scores produced across any trial",
                "trials_run": trials, "unscored_trials": unscored_trials}

    # An unscored trial counts as a failure: the denominator is every trial run.
    passing = sum(1 for s in real_scores if s >= threshold)
    pass_rate = passing / len(scores)

    return {
        "recommend_certification": pass_rate >= required_pass_rate,
        "trials_run": trials,
        "unscored_trials": unscored_trials,
        "real_scores": real_scores,
        "pass_rate": round(pass_rate, 3),
        "threshold": threshold,
        "required_pass_rate": required_pass_rate,
    }


def check_for_recurring_risk(min_occurrences=2, similarity_threshold=0.6):
    """
    Layer 8, the Beacon. Reads the fabrication_event nodes in Reflecting's
    own record (Reflector's, copied in by decision 34) — never re-derives or
    duplicates that recording. Real, direct evidence from Reflector's
    own tangle confirmed the actual need for this: 18 raw events
    collapsed into 4 genuinely distinct real queries, 2 of which
    were the SAME underlying risk phrased 2 different honest ways —
    exactly why clustering must use compare() (Phase 1's proven
    Representation-Set primitive), not raw string matching.

    Never creates a risk_pattern directly — only surfaces a real,
    candidate CLUSTER of genuinely similar queries for explicit
    human approval, mirroring the corpus's own "standard of
    excellence, never automatic" principle. A single occurrence is
    never enough; min_occurrences requires real, repeated evidence.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle

    # Decision 34: Reflector's fabrication events were copied into Reflecting's own record; new ones are its own.
    queries = list({n["payload"]["query"] for n in reflecting_tangle.nodes(domain="fabrication_event")})
    clusters = []
    used = set()

    for i, q in enumerate(queries):
        if q in used:
            continue
        cluster = [q]
        used.add(q)
        for other in queries[i + 1:]:
            if other in used:
                continue
            result = compare([q], [other], relationship_type="pattern_instance")
            if result["score"] is not None and result["score"] > similarity_threshold:
                cluster.append(other)
                used.add(other)
        if len(cluster) >= min_occurrences:
            clusters.append(cluster)

    return {
        "candidate_clusters": clusters,
        "requires_human_approval": len(clusters) > 0,
    }


def log_constraint_prediction(constraint_name, relationship_type, predicted_score, context=None):
    """
    Layer 9, the Verifier Ledger — real, honest logging of what a
    constraint predicted, at the moment it predicted it. Reuses
    Reflecting's own tangle directly, since this is exactly the same
    kind of permanent, honest record everything else already relies
    on. Deliberately does NOT judge correctness here — nothing in
    this system can honestly know that at prediction time. This
    function only records the real, honest fact that a prediction
    was made.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle

    node_id = reflecting_tangle.write_node(
        session_id=f"verifier_ledger_{constraint_name}",
        member="System",
        action="constraint_prediction",
        content=f"{constraint_name} predicted {predicted_score} for relationship_type={relationship_type}",
        payload={
            "constraint_name": constraint_name,
            "relationship_type": relationship_type,
            "predicted_score": predicted_score,
            "context": context,
        },
        domain="verifier_ledger",
    )
    return node_id


def record_constraint_outcome(prediction_node_id, actual_outcome, corrected_by="Human"):
    """
    The real, second half — records a genuine, later-arriving ground
    truth (a human correction, a later-confirmed contradiction)
    against a specific, real prior prediction. This is the actual,
    concrete data a future accuracy calculation would need — not
    built here, since accuracy math without real accumulated data
    would be premature, per the standing discipline.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle

    node_id = reflecting_tangle.write_node(
        session_id=f"verifier_ledger_outcome_{prediction_node_id}",
        member=corrected_by,
        action="constraint_outcome",
        content=f"Real outcome recorded for prediction {prediction_node_id}: {actual_outcome}",
        payload={"prediction_node_id": prediction_node_id, "actual_outcome": actual_outcome},
        domain="verifier_ledger",
        parent_ids=[prediction_node_id],
    )
    return node_id


def get_constraint_accuracy(constraint_name, relationship_type=None):
    """
    Reads real, accumulated prediction/outcome pairs for a given
    constraint, optionally filtered by relationship_type — the
    direct, concrete answer to Phase 1's own finding that a
    checker's real accuracy can genuinely differ by relationship.
    Honestly returns None when no real outcome data exists yet,
    rather than a fabricated or assumed accuracy figure.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle
    import sqlite3, json

    predictions = {n["node_id"]: n["payload"] for n in
                   reflecting_tangle.nodes(domain="verifier_ledger", action="constraint_prediction")}
    outcomes = [n["payload"] for n in reflecting_tangle.nodes(domain="verifier_ledger", action="constraint_outcome")]

    real_matches = []
    for outcome in outcomes:
        pred = predictions.get(outcome["prediction_node_id"])
        if not pred or pred["constraint_name"] != constraint_name:
            continue
        if relationship_type and pred["relationship_type"] != relationship_type:
            continue
        real_matches.append((pred["predicted_score"], outcome["actual_outcome"]))

    if not real_matches:
        return {"accuracy": None, "sample_size": 0, "detail": "no real outcome data yet"}

    return {"accuracy": None, "sample_size": len(real_matches), "detail": "real data exists; accuracy formula not yet built — premature before more real data accumulates"}


# --- Layer 11: Job Staging ---
# A real, 4th collection — deliberately, structurally separate from
# both the corpus and the tangle until promotion. Staging activity
# is NEVER tangle-recorded, per direct user correction during
# Reflector's own design history — the tangle's value comes from
# what it does NOT contain; only actual promotion is tangle-worthy.

JOB_STAGING_ROOT = os.path.expanduser("~/reflecting/job_staging")
VALID_JOB_PURPOSES = ["history", "reference", "comparative", "undirected"]


def create_job(job_name, purpose):
    """
    Real, minimal job creation — a real, plain directory, one job
    per real folder, with an explicit, required purpose declared at
    creation. Honestly rejects an unrecognized purpose rather than
    silently accepting one with no real routing behind it.
    """
    if purpose not in VALID_JOB_PURPOSES:
        return {"error": f"purpose must be one of {VALID_JOB_PURPOSES}, got '{purpose}'"}

    job_path = os.path.join(JOB_STAGING_ROOT, job_name)
    os.makedirs(job_path, exist_ok=True)

    with open(os.path.join(job_path, "_job_meta.txt"), "w") as f:
        f.write(f"purpose: {purpose}\n")

    return {"status": "created", "job_name": job_name, "purpose": purpose, "path": job_path}


def add_file_to_job(job_name, filename, content):
    """
    Real, minimal file addition to an existing job — deliberately
    just a file write, nothing more. No verification, no tangle
    write, no corpus involvement at all — staging is genuinely,
    structurally separate until real promotion happens.
    """
    job_path = os.path.join(JOB_STAGING_ROOT, job_name)
    if not os.path.isdir(job_path):
        return {"error": f"job '{job_name}' does not exist"}

    with open(os.path.join(job_path, filename), "w") as f:
        f.write(content)

    return {"status": "added", "job_name": job_name, "filename": filename}


def get_job_purpose(job_name):
    """
    Real, honest read of a job's declared purpose — returns None if
    the job or its metadata genuinely doesn't exist, never guesses.
    """
    meta_path = os.path.join(JOB_STAGING_ROOT, job_name, "_job_meta.txt")
    if not os.path.isfile(meta_path):
        return None
    with open(meta_path) as f:
        line = f.readline().strip()
    if line.startswith("purpose:"):
        return line.split(":", 1)[1].strip()
    return None


def process_job(job_name):
    """
    Real, honest purpose-based routing — connects a job's declared
    purpose to actual processing, only where that processing
    genuinely, currently exists in THIS codebase. Deliberately does
    NOT pretend to call a mechanism that isn't built yet — an honest
    "not yet implemented" is correct here, not a silent no-op or a
    fabricated result.
    """
    purpose = get_job_purpose(job_name)
    if purpose is None:
        return {"error": f"job '{job_name}' has no real, readable purpose"}

    job_path = os.path.join(JOB_STAGING_ROOT, job_name)
    files = [f for f in os.listdir(job_path) if f != "_job_meta.txt"]

    if purpose == "history":
        results = {}
        for filename in files:
            with open(os.path.join(job_path, filename)) as f:
                content = f.read()
            results[filename] = extract_narrative_elements(content)
        return {"status": "processed", "purpose": purpose, "results": results}

    # Real, honest gap — these 3 real purposes route to mechanisms
    # that exist only in Reflector's own codebase (coverage
    # decomposition, pairwise entailment, similarity clustering),
    # not yet ported into Reflecting. Reporting this plainly rather
    # than silently doing nothing or fabricating a result.
    return {
        "status": "not_yet_implemented",
        "purpose": purpose,
        "detail": f"real processing for '{purpose}' jobs is not yet built in Reflecting",
    }


def promote_job_content(job_name, filename, topic, retrieved_content=None, approved_by="Human",
                        items=None, origin="retrieved"):
    """
    Real, direct answer to 6.3 - Job Staging's own promotion step.
    Deliberately does NOT build separate certification logic - reuses
    certify_content() directly, the same real gate everything else
    promotes through, since a staged job's content deserves exactly
    the same "standard of excellence" as anything else, never a
    shortcut just because it originated in staging.

    items (optional): list of {"sentence", "quote"} certificates for the
    staged text. Without items the text has no certificates and the gate
    returns insufficient_checks.
    """
    job_path = os.path.join(JOB_STAGING_ROOT, job_name)
    file_path = os.path.join(job_path, filename)
    if not os.path.isfile(file_path):
        return {"error": f"file '{filename}' not found in job '{job_name}'"}

    with open(file_path) as f:
        content = f.read()

    return certify_content(topic, content, retrieved_content=retrieved_content,
                           approved_by=approved_by, items=items, origin=origin)


# --- Layer 12: The Certification Gate ---
# Draft -> Constraint Field verdict -> permanent, tangle-recorded
# entry. The gate certifies one verdict from verify_candidate()
# (evidence) or verify_narrative() (narrative attestation).
# evaluate_reliability_multi_trial() is no longer on the gate path.

def certify_content(topic, content, retrieved_content=None, approved_by="Human",
                    verdict=None, items=None, origin="retrieved"):
    """
    The gate itself. Certifies the CANDIDATE: the text written to the
    tangle is the sentences of the verdict, joined, never a regenerated
    version. A verdict that is not "certifiable" is refused and nothing is
    written. When no verdict is supplied, one is computed here once from
    items (or from content as one sentence with no quote, which cannot
    pass). approved_by is an explicit record of who authorized this.

    Narrative verdicts (origin "narrative", status "advisory_only") are
    recorded with action "attested_narrative" and return status
    "attested_narrative": a person vouched for the story; no sentence was
    checked against a cited quote.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle

    if verdict is None:
        if origin == "narrative":
            verdict = verify_narrative(topic, content)
        else:
            if items is None:
                text = (content or "").strip()
                items = [{"sentence": text, "quote": ""}] if text else []
            verdict = verify_candidate(topic, items, origin, retrieved_content)

    if verdict.get("origin") == "narrative":
        if verdict.get("status") != "advisory_only":
            return {
                "status": "certification_refused",
                "reason": "gate status: " + str(verdict.get("status")),
                "detail": verdict,
            }
        node_id = reflecting_tangle.write_node(
            session_id=f"attestation_{topic}",
            member=approved_by,
            action="attested_narrative",
            content=verdict["narrative_text"],
            payload={"topic": topic, "origin": "narrative", "verdict": verdict},
            domain="corpus",
        )
        return {"status": "attested_narrative", "node_id": node_id, "detail": verdict}

    if verdict.get("status") != "certifiable":
        return {
            "status": "certification_refused",
            "reason": "gate status: " + str(verdict.get("status")),
            "detail": verdict,
        }

    text = "\n\n".join(it["sentence"] for it in verdict["items"])

    node_id = reflecting_tangle.write_node(
        session_id=f"certification_{topic}",
        member=approved_by,
        action="certified_entry",
        content=text,
        payload={"topic": topic, "origin": verdict.get("origin"), "verdict": verdict},
        domain="corpus",
    )

    return {"status": "certified", "node_id": node_id, "detail": verdict}


# --- Layer 13: Human Approval — the real, written report ---
# The real, honest translation of ONE verdict object (from
# verify_candidate() or verify_narrative()) into plain, readable
# prose — no new judgment introduced here, only formatting of what
# the verdict already holds. This is the concrete first piece of a real approval
# moment: a person needs to actually READ something before approving
# it, not just see a bare number.

def verify_narrative(topic, content, risk_flag=None, constraints=None):
    """
    Narrative path (advisory only). Runs the narrative checks and records
    each one as scored or not run. The status is "advisory_only" for any
    non-empty text and is never "certifiable": no sentence is checked
    against a cited quote, so a person may only ATTEST it as narrative.
    constraints: optional {name: function(text) -> {"score", "detail"}}.
    """
    text = (content or "").strip()
    if constraints is None:
        shared = None
        if text:
            try:
                shared = extract_narrative_consensus(text)
            except Exception:
                shared = None
        constraints = {
            "coherence": lambda t: narrative_coherence_constraint(t, elements=shared),
            "consistency": lambda t: narrative_consistency_constraint(t, elements=shared),
            "citations_verbatim": lambda t: narrative_citation_check(t, elements=shared),
        }

    advisory = {}
    checks_run = []
    checks_not_run = ["evidence_checks_not_applicable_to_narrative", "second_judge_contest"]
    if risk_flag is None:
        checks_not_run.append("risk_resemblance")

    if text:
        for name, fn in constraints.items():
            try:
                result = fn(text)
                score = result.get("score")
                detail = result.get("detail")
            except Exception as e:
                score, detail = None, "error: " + str(e)
            note = ""
            contradictions = []
            if isinstance(detail, str):
                note = detail
            elif isinstance(detail, dict):
                note = str(detail.get("reason", ""))
                contradictions = [list(c) for c in detail.get("contradictions", [])]
            state = "scored" if score is not None else "not_run"
            advisory[name] = {"score": score, "state": state, "note": note,
                              "contradictions": contradictions}
            if score is not None:
                checks_run.append(name)
            else:
                checks_not_run.append(name)

    return {
        "status": "advisory_only" if text else "insufficient_checks",
        "topic": topic,
        "origin": "narrative",
        "items": [],
        "narrative_text": text,
        "advisory": advisory,
        "checks_run": checks_run,
        "checks_not_run": checks_not_run,
        "fabrication_events": [],
        "risk_flag": risk_flag,
    }


def generate_approval_report(topic, verdict):
    """
    Builds the human-readable report from ONE verdict object returned by
    verify_candidate() or verify_narrative(). Nothing here is inferred or
    generated: every line traces to a field of the verdict. Lists
    per-sentence results, checks run, checks NOT run, fabrication events
    and the risk flag.
    """
    items = verdict.get("items", [])
    is_narrative = verdict.get("origin") == "narrative"
    counts = {"pass": 0, "fail": 0, "unscored": 0}
    for it in items:
        counts[it["verdict"]] = counts.get(it["verdict"], 0) + 1

    status = verdict.get("status")
    headlines = {
        "certifiable": "CERTIFIABLE (every check that was run passed)",
        "refused": "REFUSED",
        "insufficient_checks": "INSUFFICIENT CHECKS (nothing could be compared)",
        "advisory_only": "ADVISORY ONLY (narrative; not evidence-certified)",
    }
    headline = headlines.get(status, str(status).upper())

    lines = [
        f"REPORT: {topic}",
        f"Origin: {verdict.get('origin')}",
        f"Status: {headline}",
    ]
    if is_narrative:
        lines.append("NOTE: narrative content. These checks are advisory only; no sentence was checked against a cited quote.")
        lines.append("NOTE: coherence and consistency compare extracted text by similarity and are unreliable on compound documents; citations_verbatim is the only check that tests the document text itself.")
        lines.append("")
        lines.append("Narrative text:")
        lines.append(verdict.get("narrative_text", ""))
        for name, a in verdict.get("advisory", {}).items():
            lines.append(f"    {name}: {a['state']} score={a['score']} {a['note']}".rstrip())
            if a.get("contradictions"):
                lines.append(f"        contradictions: {a['contradictions']}")
    else:
        lines.append(f"Sentences: {len(items)} (pass {counts['pass']}, fail {counts['fail']}, unscored {counts['unscored']})")

    for it in items:
        quote_text = it["quote"] if it["quote"] else "(none)"
        shown = ", ".join(f"{k}={v}" for k, v in it["checks"].items())
        lines.append("")
        lines.append(f"[{it['index']}] {it['verdict'].upper()}: {it['sentence']}")
        lines.append(f"    quote: {quote_text}")
        lines.append(f"    checks: {shown}")
        if it.get("entailment_label"):
            lines.append(f"    entailment label: {it['entailment_label']}")
        if it["decisive"]:
            lines.append("    DECISIVE: " + ", ".join(it["decisive"]))
        if it["added_words"]:
            lines.append("    words not in the quote: " + ", ".join(it["added_words"]))

    events = verdict.get("fabrication_events", [])
    risk = verdict.get("risk_flag")
    risk_text = str(risk) if risk is not None else "not run"
    lines.append("")
    lines.append(f"Fabrication events: {len(events)}")
    lines.append("Checks run: " + ", ".join(verdict.get("checks_run", [])))
    lines.append("Checks NOT run: " + ", ".join(verdict.get("checks_not_run", [])))
    lines.append("Risk flag: " + risk_text)
    lines.append("")
    if is_narrative:
        lines.append("A person attests this as narrative. It is not evidence-certified.")
    else:
        lines.append(
            "Passing these checks means each sentence is supported by the quote it cites, "
            "within the checks listed above. It does not establish that the text is true."
        )
    return "\n".join(lines)


def query_report(evaluation_outcome, question):
    """
    Answers a real, specific question about an evaluation's own
    already-computed data — deliberately NEVER a free-form model
    explanation. Only 2 real, currently-supported questions, chosen
    because they map directly to real fields already in the data;
    anything else honestly says so, rather than guessing at an
    answer with no real evidence behind it.
    """
    question_lower = question.lower()

    if "why" in question_lower and "score" in question_lower:
        scores = evaluation_outcome.get("real_scores", [])
        if not scores:
            return "No real scores were produced across any trial."
        low_score_count = sum(1 for s in scores if s < evaluation_outcome.get("threshold", 0.6))
        return (
            f"Across {len(scores)} real trials, scores were {scores}. "
            f"{low_score_count} of {len(scores)} fell below the real threshold "
            f"of {evaluation_outcome.get('threshold')}."
        )

    if "pass rate" in question_lower or "consistent" in question_lower:
        return f"The real pass rate was {evaluation_outcome.get('pass_rate')}, based on {evaluation_outcome.get('trials_run')} real trials."

    return "This question isn't yet answerable from the report's own real, recorded data."


def request_human_approval(topic, content=None, retrieved_content=None, items=None,
                           origin="retrieved", risk_flag=None, input_fn=input):
    """
    Layer 13 - verifies ONCE, shows the report, and asks a person only when
    there is something to decide. A refusal is final: no prompt, no override.
    The same verdict object goes to certify_content(), which does not recompute.

    Evidence path: items is a list of {"sentence", "quote"}. When omitted, the
    text in content is one sentence with no quote, which cannot be certified.
    Narrative path (origin="narrative"): advisory checks only; a person may
    ATTEST the text, which is recorded as attested_narrative, never certified.
    """
    if origin == "narrative":
        verdict = verify_narrative(topic, content, risk_flag=risk_flag)
        print(generate_approval_report(topic, verdict))
        print()
        if verdict["status"] != "advisory_only":
            print("(Nothing could be checked. This refusal is final.)")
            return {"status": "certification_refused",
                    "reason": "gate status: " + verdict["status"],
                    "detail": verdict}
        decision = input_fn("Attest this as narrative (NOT evidence-certified)? (yes/no): ").strip().lower()
        if decision != "yes":
            return {"status": "approval_denied", "detail": verdict}
        return certify_content(topic, None, approved_by="Human", verdict=verdict)

    if items is None:
        text = (content or "").strip()
        items = [{"sentence": text, "quote": ""}] if text else []

    verdict = verify_candidate(topic, items, origin, retrieved_content, risk_flag=risk_flag)
    report = generate_approval_report(topic, verdict)
    certifiable = verdict["status"] == "certifiable"

    prediction_node_id = log_constraint_prediction(
        "human_approval_recommendation",
        "certification_decision",
        1.0 if certifiable else 0.0,
        context=topic,
    )

    print(report)
    print()

    if not certifiable:
        print("(The automated checks do NOT recommend certification. This refusal is final.)")
        return {"status": "certification_refused",
                "reason": "gate status: " + verdict["status"],
                "detail": verdict}

    decision = input_fn("Approve certification? (yes/no): ").strip().lower()
    human_approved = decision == "yes"

    if not human_approved:
        record_constraint_outcome(prediction_node_id, "human_denied", corrected_by="Human")
        return {"status": "approval_denied", "detail": verdict}

    return certify_content(topic, None, retrieved_content=retrieved_content,
                           approved_by="Human", verdict=verdict)


def assemble_draft(topic, retrieved_content, max_claims=5):
    """
    The real, genuinely missing piece between generation and
    certification. generate_claim_by_claim() produces a list of
    separately-grounded claims; certify_content() and
    request_human_approval() both expect one, already-assembled
    real document body. Nothing previously sat between them —
    every real test so far supplied content from OUTSIDE Reflecting's
    own generation (raw retrieval, an existing staged file), never
    something Reflecting itself actually authored end to end.

    Deliberately simple, honest assembly — joins the real, surviving
    claims as plain paragraphs, in the order they were generated,
    with NO added narrative framing or transitions the model might
    invent — every sentence in the real output remains one already
    individually checked via compare(). Returns None, explicitly,
    if nothing survived, rather than assembling an empty document.
    """
    generation = generate_claim_by_claim(topic, retrieved_content, max_claims=max_claims)

    if not generation["claims"]:
        return None

    return "\n\n".join(c["claim"] for c in generation["claims"])


# --- Gate (R1c): verify the candidate text itself, sentence by sentence ---
# Each item is {"sentence": ..., "quote": ...}. Every sentence is checked
# against the quote it cites, and the quote against the retrieved material.
# A check that returns None (not run, or errored) counts as a fail.

import re as _re_gate

_GATE_NUM_RE = _re_gate.compile(r"\d+(?:[.,]\d+)*")
_GATE_WORD_RE = _re_gate.compile(r"[A-Za-z]{4,}")


def _numbers_in(text):
    return {n.replace(",", "") for n in _GATE_NUM_RE.findall(text or "")}


def numbers_contained(sentence, quote):
    """True when every number in the sentence also appears in the quote."""
    return _numbers_in(sentence) <= _numbers_in(quote)


NEGATION_WORDS = {"not", "no", "never", "cannot", "without", "none", "nor",
                  "neither", "nobody", "nothing", "nowhere"}
_NEG_TOKEN_RE = _re_gate.compile(r"[a-z]+(?:'[a-z]+)?")


def negation_count(text):
    """Counts negation words, including any word ending in n't."""
    lowered = (text or "").lower().replace("\u2019", "'").replace("\u2018", "'")
    return sum(1 for w in _NEG_TOKEN_RE.findall(lowered) if w in NEGATION_WORDS or w.endswith("n't"))


def negation_parity(sentence, quote):
    """True when the sentence and the quote contain the same number of negation words."""
    return negation_count(sentence) == negation_count(quote)


# Key-term containment: a term the corpus defines may appear in a sentence only when its quote
# contains the same term. This stops one defined term passing on another term's definition
# (a repulsor certified on the attractor quote). The terms are read from the glossary's bold entries.
KEY_TERMS_FILE = os.path.expanduser("~/reflecting/corpus_pilot/drafts/reflecting_glossary.md")
_KEY_TERM_LINE = _re_gate.compile(r"^\s*-\s+\*\*(.+?)\*\*\s+\u2014")
_key_terms_cache = {}


def load_key_terms(path=KEY_TERMS_FILE):
    """The terms the corpus defines, from lines of the form '- **Term** — definition'.
    Returns None when the glossary cannot be read, so the check is reported as not scored."""
    if path in _key_terms_cache:
        return _key_terms_cache[path]
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().split("\n")
    except OSError:
        return None
    terms = []
    for line in lines:
        match = _KEY_TERM_LINE.match(line)
        if match:
            term = match.group(1).strip()
            if term.lower().startswith("the "):
                term = term[4:]
            if term and term.lower() not in {t.lower() for t in terms}:
                terms.append(term)
    _key_terms_cache[path] = terms
    return terms


def _key_term_pattern(term):
    body = r"\s+".join(_re_gate.escape(word) for word in term.split())
    return _re_gate.compile(r"(?<![A-Za-z0-9])" + body + r"(?:s|es)?(?![A-Za-z0-9])", _re_gate.IGNORECASE)


def key_term_containment(sentence, quote, terms=None):
    """Returns (result, missing). result is True when every defined term in the sentence also
    appears in the quote, False when one does not, and None when no term list could be read."""
    terms = load_key_terms() if terms is None else terms
    if terms is None:
        return None, []
    missing = [t for t in terms
               if _key_term_pattern(t).search(sentence or "") and not _key_term_pattern(t).search(quote or "")]
    return (not missing), missing


# Subject checks (decision 38). A quote whose subject is only a pronoun does not say what it is about, so a
# sentence drawn from it can put any subject in its place; and a line spoken by someone in a worked dialogue
# ("Technician: ...") is not a plain statement. Both are closed questions about how the quote opens.
_GATE_ALWAYS_PRONOUN = {"it", "they", "he", "she", "we", "its", "their", "his", "her", "them"}
_GATE_PRONOUN_BEFORE_VERB = {"this", "these", "that", "those", "such", "both", "one"}
_GATE_VERBS = {"is", "are", "was", "were", "be", "been", "has", "have", "had", "can", "could", "will", "would",
               "may", "might", "must", "should", "shall", "does", "do", "did", "means", "makes", "shows", "gives",
               "lets", "keeps", "helps", "allows", "requires", "matters", "works", "holds", "explains"}
_GATE_OPENERS = {"and", "but", "so", "yet", "also", "then", "thus", "therefore", "however"}
_GATE_TOKEN_RE = _re_gate.compile(r"[A-Za-z][A-Za-z'\-]*")
_GATE_SPEAKER_RE = _re_gate.compile(r"^\s*([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,2})\s*:\s+\S")


def pronoun_subject(text):
    """The pronoun standing as the text's subject, or None when the text opens by naming its subject.
    "This corpus" names its subject; "This means" does not, so the second group counts only before a verb."""
    words = [w.lower() for w in _GATE_TOKEN_RE.findall(text or "")]
    while words and words[0] in _GATE_OPENERS:
        words = words[1:]
    if not words:
        return None
    if words[0] in _GATE_ALWAYS_PRONOUN:
        return words[0]
    if words[0] in _GATE_PRONOUN_BEFORE_VERB and len(words) > 1 and words[1] in _GATE_VERBS:
        return words[0]
    return None


def quote_subject_named(sentence, quote):
    """True when the quote names its own subject, or when the sentence keeps the quote's pronoun as its subject.
    False when the quote's subject is only a pronoun and the sentence puts a subject of its own in its place."""
    pronoun = pronoun_subject(quote)
    return pronoun is None or pronoun_subject(sentence) == pronoun


def quote_speaker(quote):
    """The speaker's label a quote opens with ("Technician" in "Technician: ..."), or None."""
    match = _GATE_SPEAKER_RE.match(quote or "")
    return match.group(1) if match else None


def speaker_kept(sentence, quote):
    """True when the quote opens with no speaker's label, or when the sentence names that speaker."""
    speaker = quote_speaker(quote)
    return speaker is None or bool(_key_term_pattern(speaker).search(sentence or ""))


def _find_source_index(quote, source_texts):
    needle = _normalize_for_match(quote).rstrip(" .\u2026")
    for i, s in enumerate(source_texts):
        if needle and needle in _normalize_for_match(s):
            return i
    return None


def assemble_draft_items(topic, retrieved_content, max_claims=5):
    """
    Like assemble_draft, but keeps each sentence together with the quote
    it cites. Returns a list of {"sentence", "quote"}; empty when nothing
    survived generation.
    """
    generation = generate_claim_by_claim(topic, retrieved_content, max_claims=max_claims)
    return [{"sentence": c["claim"], "quote": c["source"]} for c in generation["claims"]]


_SECOND_JUDGE = {"model": None}

_GATE_STOP = {
    "with", "that", "this", "from", "they", "them", "have", "will", "would", "could",
    "should", "there", "their", "then", "than", "when", "what", "which", "while", "also",
    "into", "over", "such", "each", "only", "been", "being", "were", "does", "your",
    "more", "most", "some", "many", "much", "very", "these", "those", "about", "because",
}


def second_judge_entails(quote, sentence):
    """
    A second, independent NLI judge (deberta-v3-large). Returns
    (True/False/None, label). None means the judge could not run, which
    the gate counts as a fail.
    """
    try:
        if _SECOND_JUDGE["model"] is None:
            from sentence_transformers import CrossEncoder
            _SECOND_JUDGE["model"] = CrossEncoder("cross-encoder/nli-deberta-v3-large")
        scores = _SECOND_JUDGE["model"].predict([(quote, sentence)])[0]
        label = ["contradiction", "entailment", "neutral"][int(np.argmax(scores))]
        return label == "entailment", label
    except Exception:
        return None, None


def _gate_same_text(a, b):
    return _normalize_for_match(a).rstrip(" .\u2026") == _normalize_for_match(b).rstrip(" .\u2026")


def verify_candidate(topic, items, origin, retrieved_content, risk_flag=None, second_judge=None, key_terms=None):
    """
    Runs once and returns ONE verdict object that the approver and the
    record both use. Per item: quote found in the retrieved material,
    quote entails the sentence (first judge), a second judge agrees
    (skipped and recorded as "verbatim" when sentence and quote are the
    same text), every number in the sentence appears in the quote, the
    sentence and quote contain the same number of negation words, and every
    term the corpus defines that appears in the sentence also appears in the quote.
    A quote whose subject is only a pronoun must keep that pronoun as the
    sentence's subject, and a quote that opens with a speaker's label must
    have that speaker named in the sentence (decision 38).
    True = pass, False = fail, None = not scored (counts as a fail). The
    item takes its weakest check. Status is "certifiable" only when every
    item passes; "insufficient_checks" when nothing was compared.
    """
    judge = second_judge or second_judge_entails
    source_texts = [r["text"] for r in (retrieved_content or [])]
    checks_run = ["quote_in_material", "quote_entails_sentence", "second_judge_entails", "number_containment",
                  "negation_parity", "key_term_containment", "quote_subject_named", "speaker_kept"]
    checks_not_run = [
        "contrast_carry_over",
        "hedge_and_quantifier_carry_over",
        "unknown_token_vs_corpus",
        "rival_consistency_contest",
    ]
    if risk_flag is None:
        checks_not_run.append("risk_resemblance")

    verdicts = []
    fabrication_events = []
    compared = False

    for index, item in enumerate(items or []):
        item = item or {}
        sentence = (item.get("sentence") or "").strip()
        quote = (item.get("quote") or "").strip()
        checks = {
            "quote_in_material": None,
            "quote_entails_sentence": None,
            "second_judge_entails": None,
            "number_containment": None,
            "negation_parity": None,
            "key_term_containment": None,
            "quote_subject_named": None,
            "speaker_kept": None,
        }
        terms_missing = []
        label = None
        label2 = None
        decisive = []
        source_index = None

        if sentence and quote and source_texts:
            compared = True
            checks["quote_in_material"] = bool(source_in_material(quote, source_texts))
            if checks["quote_in_material"]:
                source_index = _find_source_index(quote, source_texts)
                checks["number_containment"] = numbers_contained(sentence, quote)
                checks["negation_parity"] = negation_parity(sentence, quote)
                checks["key_term_containment"], terms_missing = key_term_containment(sentence, quote, key_terms)
                checks["quote_subject_named"] = quote_subject_named(sentence, quote)
                checks["speaker_kept"] = speaker_kept(sentence, quote)
                try:
                    supported, label = claim_supported_by_source(quote, sentence)
                    checks["quote_entails_sentence"] = bool(supported)
                except Exception:
                    checks["quote_entails_sentence"] = None
                if _gate_same_text(sentence, quote):
                    checks["second_judge_entails"] = True
                    label2 = "verbatim"
                else:
                    ok2, label2 = judge(quote, sentence)
                    checks["second_judge_entails"] = ok2
            else:
                decisive.append("quote_not_found_in_material")

        if checks["number_containment"] is False:
            decisive.append("number_not_in_quote")
        if checks["key_term_containment"] is False:
            decisive.append("key_term_not_in_quote")
        if checks["quote_subject_named"] is False:
            decisive.append("quote_subject_not_named")
        if checks["speaker_kept"] is False:
            decisive.append("speaker_dropped")
        if label == "contradiction":
            decisive.append("quote_contradicts_sentence")
        if label2 == "contradiction":
            decisive.append("second_judge_contradicts")

        values = list(checks.values())
        if any(v is False for v in values):
            verdict = "fail"
        elif any(v is None for v in values):
            verdict = "unscored"
        else:
            verdict = "pass"

        quote_words = {w.lower() for w in _GATE_WORD_RE.findall(quote)}
        sentence_words = {w.lower() for w in _GATE_WORD_RE.findall(sentence)} - _GATE_STOP

        for reason in decisive:
            fabrication_events.append({"index": index, "reason": reason})

        verdicts.append({
            "index": index,
            "sentence": sentence,
            "quote": quote,
            "source_index": source_index,
            "checks": checks,
            "entailment_label": label,
            "second_judge_label": label2,
            "verdict": verdict,
            "decisive": decisive,
            "added_words": sorted(sentence_words - quote_words),
            "terms_missing": terms_missing,
        })

    if not compared:
        status = "insufficient_checks"
    elif all(v["verdict"] == "pass" for v in verdicts):
        status = "certifiable"
    else:
        status = "refused"

    return {
        "status": status,
        "topic": topic,
        "origin": origin,
        "items": verdicts,
        "checks_run": checks_run,
        "checks_not_run": checks_not_run,
        "fabrication_events": fabrication_events,
        "risk_flag": risk_flag,
    }


# --- Generation (R2): numbered-source claims and quote-mode fallback ---
# The model picks a sentence by NUMBER; the quote is copied from the list by
# code, so it cannot be misquoted. Hard-wrapped lines are reflowed first.

import re as _re_gen

_GEN_END_PUNCT = (".", "!", "?", ":", ";")
_GEN_SENT_SPLIT = _re_gen.compile(r'(?<=[.!?])\s+(?=[A-Z0-9"(])')


def _gen_code_like(text):
    t = text.strip()
    if not t:
        return True
    if t.startswith(("def ", "import ", "from ", "class ", "return ", "@", "#", "$ ", ">>>", "//")):
        return True
    if _re_gen.search(r"[{}]", t):
        return True
    return "==" in t or "=>" in t or "->" in t


def _gen_is_bullet(text):
    t = text.strip()
    return t.startswith(("- ", "* ", "\u2022 ", "> ", "| ")) or bool(_re_gen.match(r"^\d+[.)]\s", t))


def _gen_is_header(text):
    t = text.strip()
    return t.isupper() and len(t) > 3


def _gen_is_label(text):
    return bool(_re_gen.match(r"^[A-Za-z][A-Za-z0-9 /&-]{0,40}:\s*$", text.strip()))


def _gen_is_title_like(text):
    t = text.strip()
    words = t.split()
    if not words or len(words) > 10 or t.endswith(_GEN_END_PUNCT):
        return False
    long_words = [w for w in words if len(w) > 3]
    return bool(long_words) and all(w[0].isupper() for w in long_words)


def _gen_can_join(prev, line):
    stripped_prev = prev.rstrip().rstrip("\"')]\u201d\u2019")
    if stripped_prev.endswith(_GEN_END_PUNCT):
        return False
    if _gen_code_like(prev) or _gen_code_like(line):
        return False
    if _gen_is_bullet(line) or _gen_is_header(prev) or _gen_is_header(line):
        return False
    if _gen_is_label(prev) or _gen_is_label(line):
        return False
    if _gen_is_title_like(prev):
        return False
    return True


def reflow_text(text):
    """Joins hard-wrapped lines into logical lines; blank lines break paragraphs."""
    out = []
    prev = None
    for raw in (text or "").split("\n"):
        line = raw.strip()
        if not line:
            prev = None
            continue
        if prev is not None and out and _gen_can_join(out[-1], line):
            out[-1] = out[-1] + " " + line
        else:
            out.append(line)
        prev = out[-1]
    return out


_GEN_METADATA = _re_gen.compile(
    r"^(SUBJECT|TITLE|DATE|AUTHOR|TAGS?|KEYWORDS|CATEGORY|FILE|DOCUMENT)\s*:", _re_gen.IGNORECASE)


def _gen_is_metadata(text):
    return bool(_GEN_METADATA.match(text.strip()))


def split_evidence_sentences(retrieved_content, min_chars=25, min_words=4, max_chars=500):
    """
    Returns a list of {"text", "chunk"} sentences taken from the retrieved
    chunks after reflow. Every sentence is a whitespace-normalized substring
    of its chunk, so it passes source_in_material by construction. ALL-CAPS
    headers, metadata lines and code-like lines are skipped.
    """
    sentences = []
    seen = set()
    for chunk_index, item in enumerate(retrieved_content or []):
        for line in reflow_text(item.get("text", "")):
            for piece in _GEN_SENT_SPLIT.split(line):
                s = piece.strip()
                if len(s) < min_chars or len(s) > max_chars:
                    continue
                if len(s.split()) < min_words or _gen_code_like(s):
                    continue
                if _gen_is_header(s) or _gen_is_metadata(s):
                    continue
                key = " ".join(s.lower().split())
                if key in seen:
                    continue
                seen.add(key)
                sentences.append({"text": s, "chunk": chunk_index})
    return sentences


def _rank_by_topic(topic, sentences):
    model = get_shared_embedding()
    t = np.array(model._get_text_embedding(topic))
    scored = []
    for s in sentences:
        e = np.array(model._get_text_embedding(s["text"]))
        sim = float(np.dot(t, e) / (np.linalg.norm(t) * np.linalg.norm(e) + 1e-8))
        scored.append((sim, s))
    scored.sort(key=lambda pair: -pair[0])
    return scored


class ModelReply(str):
    """The model's reply text, carrying Ollama's done_reason: "stop" when the model finished on its own, "length"
    when the length limit stopped it. It reads as ordinary text everywhere it is used."""

    def __new__(cls, text, done_reason=None):
        reply = super().__new__(cls, text)
        reply.done_reason = done_reason
        return reply


# num_predict is the longest reply in tokens. Drafting uses the default of 200; Talk passes its own from
# service/settings.py, where -1 means no limit. The reply carries Ollama's done_reason (November 23).
def _ollama_ask(prompt, num_predict=200):
    response = requests.post(OLLAMA_URL, json={
        "model": DRAFT_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"num_predict": num_predict},
    }, timeout=900)
    data = response.json()
    return ModelReply(data.get("message", {}).get("content", "").strip(), data.get("done_reason"))


def generate_claims_numbered(topic, retrieved_content, max_claims=5, limit=25, ask=None):
    """
    One claim at a time. The model sees up to `limit` numbered sentences
    (the most topic-relevant, kept in their original order) and answers
    CLAIM plus SOURCE_NUMBER. The quote is copied from the list by code.
    A claim survives only when its quote entails it, every number in it
    appears in the quote, and it is not redundant. Each rejection is counted.
    Returns {"status", "items", "attempted", "survived", rejection counts,
    "sentences_available"}.
    """
    ask = ask or _ollama_ask
    sentences = split_evidence_sentences(retrieved_content)
    counts = {
        "rejected_bad_number": 0,
        "rejected_not_entailed": 0,
        "rejected_number_not_in_quote": 0,
        "rejected_redundant": 0,
        "rejected_unparsed": 0,
    }
    if not sentences:
        return {"status": "no_sentences", "items": [], "attempted": 0, "survived": 0,
                "sentences_available": 0, **counts}

    ranked = _rank_by_topic(topic, sentences)[:limit]
    keep_ids = {id(s) for _, s in ranked}
    numbered = [s for s in sentences if id(s) in keep_ids]
    listing = "\n".join(f"{i + 1}. {s['text']}" for i, s in enumerate(numbered))

    items = []
    attempted = 0
    for _ in range(max_claims):
        attempted += 1
        prompt = (
            f"Using only the numbered sentences below, state ONE specific claim about "
            f"{topic} that one of these sentences directly supports, about an aspect not "
            f"yet covered by the claims already stated. Then give the number of the "
            f"sentence that supports it.\n\n"
            f"Format exactly as:\nCLAIM: <your claim>\nSOURCE_NUMBER: <number>\n\n"
            f"SENTENCES:\n{listing}\n\n"
            f"ALREADY STATED: {'; '.join(i['sentence'] for i in items) or 'none yet'}"
        )
        raw = ask(prompt)
        claim = None
        for line in (raw or "").split("\n"):
            if line.upper().startswith("CLAIM:"):
                claim = line.split(":", 1)[1].strip()
                break
        match = _re_gen.search(r"SOURCE[_ ]NUMBER\s*:\s*\[?(\d+)\]?", raw or "", _re_gen.IGNORECASE)
        if not claim or not match:
            counts["rejected_unparsed"] += 1
            continue
        number = int(match.group(1))
        if number < 1 or number > len(numbered):
            counts["rejected_bad_number"] += 1
            continue
        quote = numbered[number - 1]["text"]
        supported, _label = claim_supported_by_source(quote, claim)
        if not supported:
            counts["rejected_not_entailed"] += 1
            continue
        if not numbers_contained(claim, quote):
            counts["rejected_number_not_in_quote"] += 1
            continue
        if is_redundant_claim(claim, [i["sentence"] for i in items]):
            counts["rejected_redundant"] += 1
            continue
        items.append({"sentence": claim, "quote": quote, "source_number": number})

    return {
        "status": "drafted" if items else "insufficient_grounded_material",
        "items": items,
        "attempted": attempted,
        "survived": len(items),
        "sentences_available": len(sentences),
        **counts,
    }


def quote_mode_items(topic, retrieved_content, k=3):
    """
    Fallback: the k retrieved sentences most similar to the topic, verbatim.
    Each item's sentence IS its quote, so it is quotation, not a claim.
    """
    sentences = split_evidence_sentences(retrieved_content)
    if not sentences:
        return []
    ranked = _rank_by_topic(topic, sentences)[:k]
    return [{"sentence": s["text"], "quote": s["text"], "source_number": None} for _, s in ranked]


def draft_items(topic, retrieved_content, max_claims=5, ask=None, k=3):
    """
    Numbered-claim generation first; if nothing survives, quote mode.
    Returns {"mode", "origin", "items", "generation"}. mode is "claims",
    "quote" or "none". origin is "retrieved" for claims and
    "retrieved_quote" for verbatim quotation, so the report can say which.
    """
    generation = generate_claims_numbered(topic, retrieved_content, max_claims=max_claims, ask=ask)
    if generation["items"]:
        return {"mode": "claims", "origin": "retrieved", "items": generation["items"], "generation": generation}
    quotes = quote_mode_items(topic, retrieved_content, k=k)
    if quotes:
        return {"mode": "quote", "origin": "retrieved_quote", "items": quotes, "generation": generation}
    return {"mode": "none", "origin": "retrieved", "items": [], "generation": generation}


# --- Layer 16: Correction / Supersession ---
# The tangle is append-only by design — a certified entry can never
# be silently edited. A correction is always a NEW node, explicitly
# referencing the one it replaces, going through the same real
# certification and human approval as anything else. The original
# stays fully intact for honest provenance. Design settled directly:
# retrieval prefers the current version by DEFAULT, but never
# silently — the returned result always honestly discloses its own
# real lineage, current or superseded, rather than hiding it.

def supersede_content(old_node_id, topic, new_content, retrieved_content=None, approved_by="Human",
                      items=None, origin="retrieved", input_fn=input):
    """
    A real correction, never a silent edit. Every refusal happens BEFORE any
    prompt, so a refused supersession never writes a node. The old node must
    exist, must not already be superseded, and must be a certified_entry
    (evidence) or an attested_narrative (narrative). The new content must be of
    the same class: evidence replaces evidence and narrative replaces narrative,
    so a correction can never silently change what a node's guarantee means.

    The old node must also verify against its stored hash (verify_node). A node
    that does not verify is refused; verify_node only reports, and writes nothing.

    The new text then needs the SAME real approval as any other record
    (request_human_approval). The link is a new supersede node in the chain
    (decision 34), so neither node is changed and both still verify. The
    predecessor is read from that node (get_predecessor).

    items (optional): certificates for the new evidence text, passed to the gate.
    Without items new evidence text cannot be certified.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle
    import sqlite3

    old = reflecting_tangle.get_node(old_node_id)
    row = (old["superseded_by"], old["action"]) if old else None
    if row is None:
        return {"status": "supersession_refused",
                "detail": f"node_id {old_node_id} not found"}
    if row[0]:
        return {"status": "supersession_refused",
                "detail": f"{old_node_id} is already superseded by {row[0]}"}

    classes = {"certified_entry": "evidence", "attested_narrative": "narrative"}
    old_class = classes.get(row[1])
    if old_class is None:
        return {"status": "supersession_refused",
                "detail": f"{old_node_id} has action {row[1]}, which cannot be superseded"}
    new_class = "narrative" if origin == "narrative" else "evidence"
    if new_class != old_class:
        return {"status": "supersession_refused",
                "detail": f"a {old_class} node can only be superseded by {old_class} content, not {new_class} content"}

    if reflecting_tangle.verify_node(old_node_id) is not True:
        return {"status": "supersession_refused",
                "detail": f"{old_node_id} does not verify against its stored hash, "
                          "so it cannot be superseded"}

    expected_status = "attested_narrative" if new_class == "narrative" else "certified"
    outcome = request_human_approval(topic, new_content, retrieved_content=retrieved_content,
                                     items=items, origin=origin, input_fn=input_fn)

    if outcome["status"] != expected_status:
        return {"status": "supersession_denied", "detail": outcome}

    new_node_id = outcome["node_id"]

    # Decision 34: the link is a supersede node in the chain, never an edit of the old node.
    try:
        reflecting_tangle.supersede_node(old_node_id, new_node_id, approved_by, "a correction approved as a new record")
        linked = 1
    except ValueError:
        linked = 0

    if linked != 1:
        return {"status": "supersession_failed",
                "detail": "the new node was recorded but the link to the old node was not recorded",
                "old_node_id": old_node_id, "new_node_id": new_node_id}

    return {"status": "superseded", "old_node_id": old_node_id, "new_node_id": new_node_id}


def get_predecessor(node_id):
    """
    The node(s) that node_id replaced, read from the supersede nodes in the chain.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle
    import sqlite3

    return reflecting_tangle.predecessors(node_id)


def get_current_version(node_id):
    """
    Real, honest lineage resolution: follows superseded_by forward until it
    reaches a node with none, and returns that as the current version along
    with the full lineage. Reads the superseded_by column; falls back to the
    old payload key for nodes superseded before the fix. Stops with an error
    if the chain ever loops.
    """
    import sys
    sys.path.insert(0, os.path.expanduser("~/reflecting/tangle"))
    import reflecting_tangle
    import sqlite3, json

    return reflecting_tangle.current_version(node_id)


# --- Layer 3: Stage 1, the four-way classification ---

def has_structural_evidence(content):
    """
    Positively framed: does genuine structural evidence exist?
    Wraps classify_content_type()'s existing header check, which
    is purely mechanical. Any known structured header found counts.
    """
    return classify_content_type(content)["content_type"] == "structured"


def classify_content_four_way(content, narrative_trials=5):
    """
    Stage 1 of the four-way redesign. Two independent checks, each
    asking whether real evidence exists:
      structural: header check (mechanical)
      narrative:  has_narrative_evidence_multi_trial() (model-based,
                  multi-trial because single calls proved inconsistent)
    The honest combination gives one of four labels: structured,
    narrative, both, or neither. Returns the narrative trial detail
    too, so the evidence behind the label stays inspectable.
    """
    structural = has_structural_evidence(content)
    narrative_result = has_narrative_evidence_multi_trial(content, trials=narrative_trials)
    narrative = narrative_result["has_narrative_evidence"]

    if structural and narrative:
        label = "both"
    elif structural:
        label = "structured"
    elif narrative:
        label = "narrative"
    else:
        label = "neither"

    return {
        "classification": label,
        "structural_evidence": structural,
        "narrative_evidence": narrative,
        "narrative_detail": narrative_result,
    }
