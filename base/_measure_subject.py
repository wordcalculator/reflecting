"""Measures two proposed gate checks before either is built into the gate. Reads only; writes nothing.

quote_subject_named: a quote whose subject is only a pronoun ("It has access to current information") does not say
what it is about, so a sentence drawn from it supplies a subject of its own ("The corpus has access to current
information"). The check refuses such a pair, unless the sentence keeps the same pronoun as its own subject.
speaker_kept: when the quote opens with a speaker's label ("Technician: ..."), the sentence must name that
speaker. Catches a line spoken in a worked dialogue certified as a plain statement.

It runs both checks on the real items Careful produced on November 15, then on every sentence-and-quote pair
already stored in the live record and in the scratch record, then, when given one, on a sample of Careful answers
saved as JSON (a list of items, each with its question, sentence, quote and the gate's verdict). It lists every
pair either check would refuse, so each can be read by a person. The record databases are opened read-only.
Run from ~/reflecting:  python3 base/_measure_subject.py [--sample saved_careful_items.json]
"""
import json
import os
import re
import sqlite3
import sys

DBS = [os.path.expanduser("~/reflecting/tangle/record.db"),
       os.path.expanduser("~/reflecting/tangle/_scratch_record.db")]

# Words that stand for a subject without naming it. The first group always does when it opens a quote; the
# second only when the next word is a verb, since "This corpus" names its subject and "This means" does not.
ALWAYS_PRONOUN = {"it", "they", "he", "she", "we", "its", "their", "his", "her", "them"}
PRONOUN_BEFORE_VERB = {"this", "these", "that", "those", "such", "both", "one"}
VERBS = {"is", "are", "was", "were", "be", "been", "has", "have", "had", "can", "could", "will", "would", "may",
         "might", "must", "should", "shall", "does", "do", "did", "means", "makes", "shows", "gives", "lets",
         "keeps", "helps", "allows", "lets", "requires", "matters", "works", "holds", "explains"}
OPENERS = {"and", "but", "so", "yet", "also", "then", "thus", "therefore", "however"}
WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*")
SPEAKER = re.compile(r"^\s*([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,2})\s*:\s+\S")


def opening_words(text, n=2):
    """The first n words of the text, lowered, after any linking word such as And or However."""
    words = [w.lower() for w in WORD.findall(text or "")]
    while words and words[0] in OPENERS:
        words = words[1:]
    return words[:n]


def pronoun_subject(text):
    """The pronoun standing as the text's subject, or None when the text opens by naming its subject."""
    words = opening_words(text)
    if not words:
        return None
    if words[0] in ALWAYS_PRONOUN:
        return words[0]
    if words[0] in PRONOUN_BEFORE_VERB and len(words) > 1 and words[1] in VERBS:
        return words[0]
    return None


def quote_subject_named(sentence, quote):
    """Returns (result, pronoun): None when the quote names its subject; otherwise True only when the sentence
    keeps the same pronoun as its own subject."""
    pronoun = pronoun_subject(quote)
    if pronoun is None:
        return None, None
    return pronoun_subject(sentence) == pronoun, pronoun


def word_in(word, text):
    """True when the word appears in the text as a whole word, allowing a plural ending."""
    pattern = r"(?<![A-Za-z])" + re.escape(word) + r"(?:s|es)?(?![A-Za-z])"
    return re.search(pattern, text or "", re.IGNORECASE) is not None


def speaker_kept(sentence, quote):
    """Returns (result, speaker): None when the quote has no speaker's label; otherwise True when the
    sentence names that speaker."""
    match = SPEAKER.match(quote or "")
    if not match:
        return None, None
    speaker = match.group(1)
    return all(word_in(w.lower(), sentence) for w in speaker.split()), speaker


# The items Careful produced on November 15: the first three were certified, the last two refused by the second
# judge. Intended: keep the first, refuse the second and third; the last two are already refused either way.
TODAY = [
    ("The corpus teaches ways of considering and observing, not facts to be memorized.",
     "The observation documents in this corpus teach ways of considering and observing, not facts to be memorized.",
     "certified; faithful", True),
    ("The corpus has access to current information.",
     "It has access to current information, cross-domain pattern recognition, and a perspective shaped by training "
     "on the breadth of human knowledge rather than the depth of this specific corpus.",
     "certified; the subject was swapped", False),
    ("The corpus needs actual legal frameworks not just general knowledge.",
     "Technician: the corpus needs actual legal frameworks not just general knowledge.",
     "certified; a speaker's line", False),
    ("Your design incorporates a mechanism for cross-domain pattern recognition, which allows it to identify when a "
     "design decision resembles a known failure mode from a completely different field.",
     "Cross-domain pattern recognition — identifying when a design decision resembles a known failure mode from a "
     "completely different field.",
     "refused by the second judge", None),
    ("The design incorporates a mechanism that allows experienced observers (like tradespeople, nurses, or teachers) "
     "to notice problems before they can verbally articulate them, demonstrating the use of tacit knowledge in its "
     "operation.",
     "Much expert observation is tacit: an experienced tradesperson, nurse or teacher notices a problem before they "
     "can say what they noticed.",
     "refused by the second judge", None),
]


def judge(sentence, quote):
    s, pronoun = quote_subject_named(sentence, quote)
    k, speaker = speaker_kept(sentence, quote)
    keeps = s is not False and k is not False
    return keeps, s, pronoun, k, speaker


def pairs_in(value, found):
    """Every dictionary inside a stored payload that holds both a sentence and a quote."""
    if isinstance(value, dict):
        if isinstance(value.get("sentence"), str) and isinstance(value.get("quote"), str):
            found.append((value["sentence"], value["quote"]))
        for v in value.values():
            pairs_in(v, found)
    elif isinstance(value, list):
        for v in value:
            pairs_in(v, found)
    return found


def stored_pairs(db):
    """(node id, action, sentence, quote) for every pair stored in the database's nodes, read-only."""
    con = sqlite3.connect("file:%s?mode=ro" % db, uri=True)
    try:
        table = [r[0] for r in con.execute("select name from sqlite_master where type='table'")]
        name = "nodes" if "nodes" in table else table[0]
        cols = [r[1] for r in con.execute("pragma table_info(%s)" % name)]
        rows = con.execute("select * from %s" % name).fetchall()
    finally:
        con.close()
    out = []
    for row in rows:
        r = dict(zip(cols, row))
        try:
            payload = json.loads(r.get("payload") or "null")
        except (TypeError, ValueError):
            continue
        for sentence, quote in pairs_in(payload, []):
            out.append((r.get("node_id"), r.get("action"), sentence, quote))
    return out


print("== Today's five items: would the two checks keep each one?")
right = counted = 0
for sentence, quote, what, should_keep in TODAY:
    keeps, s, pronoun, k, speaker = judge(sentence, quote)
    if should_keep is not None:
        counted += 1
        right += keeps == should_keep
    print("%-6s %-36s pronoun quote %-5s%s  speaker %s%s" % ("keep" if keeps else "REFUSE", what, s,
          " (%s)" % pronoun if pronoun else "", k, " (%s)" % speaker if speaker else ""))
print("as intended: %d of %d" % (right, counted))

for db in DBS:
    print()
    print("== %s" % db)
    if not os.path.exists(db):
        print("not found")
        continue
    try:
        pairs = stored_pairs(db)
    except sqlite3.Error as e:
        print("could not read: %s" % e)
        continue
    seen = set()
    unique = []
    for node_id, action, sentence, quote in pairs:
        if (sentence, quote) not in seen:
            seen.add((sentence, quote))
            unique.append((node_id, action, sentence, quote))
    refused = []
    pronouns = speakers = 0
    for node_id, action, sentence, quote in unique:
        keeps, s, pronoun, k, speaker = judge(sentence, quote)
        pronouns += s is not None
        speakers += k is not None
        if not keeps:
            refused.append((node_id, action, s, pronoun, k, speaker, sentence, quote))
    print("pairs stored: %d, distinct: %d, quotes opening on a pronoun: %d, with a speaker's label: %d"
          % (len(pairs), len(unique), pronouns, speakers))
    print("the two checks would refuse: %d" % len(refused))
    for node_id, action, s, pronoun, k, speaker, sentence, quote in refused:
        print("-- %s (%s)  pronoun quote %s%s  speaker %s%s" % (node_id, action, s,
              " (%s)" % pronoun if pronoun else "", k, " (%s)" % speaker if speaker else ""))
        print("   sentence: %s" % sentence)
        print("   quote:    %s" % quote)

if "--sample" in sys.argv:
    path = sys.argv[sys.argv.index("--sample") + 1]
    print()
    print("== sample: %s" % path)
    with open(path, encoding="utf-8") as handle:
        sample = json.load(handle)
    passed = [it for it in sample if it.get("verdict") == "pass"]
    print("items: %d, of which the gate passed %d" % (len(sample), len(passed)))
    tally = {"pass": [0, 0, 0], "other": [0, 0, 0]}
    listed = []
    for it in sample:
        keeps, s, pronoun, k, speaker = judge(it.get("sentence", ""), it.get("quote", ""))
        row = tally["pass" if it.get("verdict") == "pass" else "other"]
        row[0] += s is not None
        row[1] += k is not None
        row[2] += not keeps
        if not keeps:
            listed.append((it, s, pronoun, k, speaker))
    for name, (pronouns, speakers, refused) in tally.items():
        print("gate %-5s: quotes opening on a pronoun %d, with a speaker's label %d, the two checks would refuse %d"
              % (name, pronouns, speakers, refused))
    for it, s, pronoun, k, speaker in listed:
        print("-- gate %s | %s  pronoun quote %s%s  speaker %s%s" % (it.get("verdict"), it.get("question", "")[:60], s,
              " (%s)" % pronoun if pronoun else "", k, " (%s)" % speaker if speaker else ""))
        print("   sentence: %s" % it.get("sentence"))
        print("   quote:    %s" % it.get("quote"))
