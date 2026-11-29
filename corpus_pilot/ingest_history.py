"""ingest_history.py — loads the decision logs in corpus_pilot/history into the History stage (pilot_history).
Talk also searches it when History is the best match (decision 47); otherwise it is searched only when chosen. A dry run by default; --write stores the points, and it refuses to overwrite an existing collection."""
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb
from llama_index.core.schema import MetadataMode, TextNode

# Decision 31: history documents (decision logs, and later handoffs and test results) are kept in their own
# History stage, apart from the teaching corpus. The stage is searched only when a person chooses it.
HISTORY = os.path.expanduser("~/reflecting/corpus_pilot/history")
COLLECTION = "pilot_history"
REQUIRED = ("document_type", "stable_id", "trust", "status")
# Every document here is one of these kinds; a teaching document belongs in drafts instead.
HISTORY_TYPES = ("decision_log", "handoff", "test_result")
# Title and section go into the embedding; these labels are stored but kept out of it.
EMBED_EXCLUDED = ["stable_id", "chunk_id", "document_type", "trust", "status"]
LONG = 1200  # about 256 tokens, the most the embedding model reads


def parse(path):
    """Returns (front matter dict, title, [{"section", "lines"}]) for one Markdown document."""
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().split("\n")
    meta, body = {}, lines
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                for line in lines[1:i]:
                    key, _, value = line.partition(":")
                    meta[key.strip()] = value.strip()
                body = lines[i + 1:]
                break
    title, sections, current = None, [], None
    for line in body:
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            current = {"section": line[3:].strip(), "lines": []}
            sections.append(current)
        elif current is not None:
            current["lines"].append(line)
    return meta, title, sections


def plain(lines):
    """Section text with list dashes and bold marks removed; the words stay exactly as written."""
    return "\n".join(re.sub(r"^\s*-\s+", "", line).replace("**", "") for line in lines).strip()


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


nodes, problems, long_chunks, seen = [], [], [], set()
files = sorted(f for f in os.listdir(HISTORY) if f.endswith(".md"))
if not files:
    problems.append("no .md documents in %s" % HISTORY)
for name in files:
    meta, title, sections = parse(os.path.join(HISTORY, name))
    stem = name[:-3]
    missing = [key for key in REQUIRED if not meta.get(key)]
    if missing:
        problems.append("%s: missing front matter %s" % (name, missing))
    if meta.get("document_type") not in HISTORY_TYPES:
        problems.append("%s: document_type %r is not a history kind %s" % (name, meta.get("document_type"), HISTORY_TYPES))
    if meta.get("stable_id") != stem:
        problems.append("%s: stable_id %r does not match the file name" % (name, meta.get("stable_id")))
    if not title:
        problems.append("%s: no '# ' title line" % name)
    if not sections:
        problems.append("%s: no '## ' sections" % name)
    long_here = 0
    for sec in sections:
        text = plain(sec["lines"])
        chunk_id = "%s#%s" % (stem, slug(sec["section"]))
        if not text:
            problems.append("%s: empty section %r" % (name, sec["section"]))
        if chunk_id in seen:
            problems.append("%s: duplicate chunk %s" % (name, chunk_id))
        seen.add(chunk_id)
        if len(text) > LONG:
            long_here += 1
            long_chunks.append((len(text), chunk_id))
        metadata = {"title": title, "section": sec["section"], "chunk_id": chunk_id, "stable_id": stem,
                    "document_type": meta.get("document_type"), "trust": meta.get("trust"),
                    "status": meta.get("status")}
        nodes.append(TextNode(id_=str(uuid.uuid5(uuid.NAMESPACE_URL, chunk_id)), text=text, metadata=metadata,
                              excluded_embed_metadata_keys=EMBED_EXCLUDED, excluded_llm_metadata_keys=EMBED_EXCLUDED))
    print("  %-34s %-13s %2d sections%s" % (stem, meta.get("document_type"), len(sections),
                                           "  (%d long)" % long_here if long_here else ""))

print("\ndocuments: %d | chunks: %d | problems: %d | chunks over %d characters: %d"
      % (len(files), len(nodes), len(problems), LONG, len(long_chunks)))
for problem in problems:
    print("  PROBLEM:", problem)
for size, chunk_id in sorted(long_chunks, reverse=True)[:5]:
    print("  longest: %5d chars  %s" % (size, chunk_id))
if nodes:
    print("\nwhat gets embedded for the first chunk (labels should be absent):")
    print(nodes[0].get_content(metadata_mode=MetadataMode.EMBED)[:200])

if "--write" not in sys.argv:
    print("\nDRY RUN: nothing written. Run again with --write to store these chunks.")
    sys.exit(0)

if problems:
    print("\nSTOP: problems found above. Nothing written.")
    sys.exit(1)
client = rb.get_qdrant_client()
if COLLECTION in [c.name for c in client.get_collections().collections]:
    print("\nSTOP: collection %s already exists. Nothing written; delete it explicitly to rebuild." % COLLECTION)
    sys.exit(1)
rb.get_index(COLLECTION).insert_nodes(nodes)
print("\nwritten: %s now holds %d points" % (COLLECTION, client.count(COLLECTION).count))
