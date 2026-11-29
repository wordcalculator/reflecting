"""ingest_sections.py — loads the Reference documents into the Reference stage (pilot_reference).
One point per section. A dry run by default; --write stores the points, and it refuses to overwrite an existing collection."""
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb
from llama_index.core.schema import MetadataMode, TextNode

REF = os.path.expanduser("~/reflecting/corpus_pilot/reference")
# Decision 34: the originals were copied in, with their md5s in the record's first node.
ORIGINALS = os.path.expanduser("~/reflecting/corpus_pilot/reference/originals")
COLLECTION = "pilot_reference"
EXPECTED_CHUNKS = 22
# Title and section go into the embedding; these labels are stored but kept out of it.
EMBED_EXCLUDED = ["stable_id", "chunk_id", "kind", "trust", "status", "domain", "source_file"]


def parse(path):
    """Returns (front matter dict, title, [{"section", "lines"}]) for one Markdown source."""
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


def norm(text):
    return " ".join(text.lower().replace("\u2019", "'").split())


nodes, all_found = [], True
for name in sorted(f for f in os.listdir(REF) if f.endswith(".md")):
    meta, title, sections = parse(os.path.join(REF, name))
    with open(os.path.join(ORIGINALS, meta["source_file"]), encoding="utf-8") as handle:
        original = norm(handle.read())
    print("%s  (%s, trust=%s, status=%s)" % (name, title, meta.get("trust"), meta.get("status")))
    for sec in sections:
        text = plain(sec["lines"])
        chunk_id = "%s#%s" % (meta["stable_id"], slug(sec["section"]))
        found = norm(text) in original
        all_found = all_found and found
        print("   %-55s %5d chars  in original: %s" % (chunk_id, len(text), found))
        metadata = {"title": title, "section": sec["section"], "chunk_id": chunk_id,
                    "stable_id": meta["stable_id"], "kind": meta.get("kind"), "trust": meta.get("trust"),
                    "status": meta.get("status"), "domain": meta.get("domain"), "source_file": meta["source_file"]}
        nodes.append(TextNode(id_=str(uuid.uuid5(uuid.NAMESPACE_URL, chunk_id)), text=text, metadata=metadata,
                              excluded_embed_metadata_keys=EMBED_EXCLUDED, excluded_llm_metadata_keys=EMBED_EXCLUDED))

print("\nchunks: %d (expected %d) | every chunk found word for word in its original: %s"
      % (len(nodes), EXPECTED_CHUNKS, all_found))
print("\nwhat gets embedded for the first chunk (labels should be absent):")
print(nodes[0].get_content(metadata_mode=MetadataMode.EMBED)[:220])

if "--write" not in sys.argv:
    print("\nDRY RUN: nothing written. Run again with --write to store these chunks.")
    sys.exit(0)

if len(nodes) != EXPECTED_CHUNKS or not all_found:
    print("\nSTOP: chunk count or word check failed. Nothing written.")
    sys.exit(1)
client = rb.get_qdrant_client()
if COLLECTION in [c.name for c in client.get_collections().collections]:
    print("\nSTOP: collection %s already exists. Nothing written; delete it explicitly to rebuild." % COLLECTION)
    sys.exit(1)
rb.get_index(COLLECTION).insert_nodes(nodes)
print("\nwritten: %s now holds %d points" % (COLLECTION, client.count(COLLECTION).count))
