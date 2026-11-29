"""Reflecting service settings: the one place where paths, stages, limits and addresses are set.
The service and every front end read these values. Change a value here, and only here."""
import os

HOME = os.path.expanduser("~/reflecting")

# Stages of trust, by plain name, and the Qdrant collection that holds each one.
STAGES = {"Drafts": "pilot_drafts", "Reference": "pilot_reference", "History": "pilot_history"}
# The corpus map's topic groups, in the map's order. Only the stages in GROUPED_STAGES carry them.
GROUPS = ["Foundation", "Ways Of Observing", "Fields And Traditions", "Making The Corpus"]
GROUPED_STAGES = {"Drafts"}
# Decision 31: the stages searched together when no stage is chosen. History is searched only when chosen.
ALL_AT_ONCE_STAGES = ["Drafts", "Reference"]
# Decision 47: Talk, with no stage chosen, also takes these stages' meaning results, and only when the best of
# them scores above the best of ALL_AT_ONCE_STAGES; their keyword hits are never taken. Careful and For the
# record keep decision 31. Measured November 24 on 71 real questions: one changed, the question about decision 46.
TALK_LEADING_STAGES = ["History"]

# Retrieval and questions.
MEANING_RESULTS = 5
KEYWORD_LIMIT = 10
QUESTION_MAX_CHARS = 500

# The record. Scratch is the default; live is chosen explicitly when the service is opened.
# Decision 34: the record is the chain in record.db; the first record, reflecting.db, is kept as a read-only archive.
SCRATCH_DB = os.path.join(HOME, "tangle", "_scratch_record.db")
LIVE_DB = os.path.join(HOME, "tangle", "record.db")
MODES = {"scratch": SCRATCH_DB, "live": LIVE_DB}

# The conversation log, kept beside the record and apart from it. Scratch and live follow the record's mode.
SCRATCH_LOG = os.path.join(HOME, "tangle", "_scratch_conversations.db")
LIVE_LOG = os.path.join(HOME, "tangle", "conversations.db")
LOGS = {"scratch": SCRATCH_LOG, "live": LIVE_LOG}

# The glossary that supplies the defined terms for the key-term check.
GLOSSARY = os.path.join(HOME, "corpus_pilot", "drafts", "reflecting_glossary.md")

# The drafting model, reached through Ollama on this machine. The gate's two judges stay fixed
# in reflecting_base, because the checks were measured on them.
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
DRAFT_MODEL = "mistral"
DRAFT_MAX_CLAIMS = 4

# Web search through SearXNG on this machine. Keep it off until it is switched on here;
# even then, each search still waits for the person's consent.
WEB_ENABLED = False
SEARXNG_URL = "http://localhost:8888/search"

# How careful each question is, in order from lightest to strictest.
CARE_LEVELS = ["talk", "careful", "record"]

# Talk (decision 30) and the Familiarity dial (decision 32) share one line, measured November 8, 2026 (provisional).
# A question is covered, and the dial at least middle, when its best meaning score reaches TALK_COVERED_SCORE
# or a keyword hit is on a term the glossary defines; the dial is high from FAMILIAR_SCORE.
TALK_COVERED_SCORE = 0.22
FAMILIAR_SCORE = 0.40
# Decision 33: the baseline's drafts in Drafts are working ground, accepted to test against but not vouched for.
WORKING_GROUND_TRUST = {"claude_draft"}
WORKING_GROUND_STAGES = {"Drafts"}
# The Source trust dial by the share of vouched sections: low below a third, middle below two thirds, high above.
SOURCE_TRUST_MIDDLE = 1 / 3
SOURCE_TRUST_HIGH = 2 / 3
# Decision 33: who vouches today (any user later), and the rules a vouch is given under.
VOUCHER = "Matty"
RULES_VERSION = "decision-33"
TALK_DEFINED_HITS = 2
TALK_MEANING_RESULTS = 3
TALK_SECTION_CHARS = 1000
# The longest Talk answer, in tokens; -1 lets the model finish on its own (November 22). Drafting keeps 200.
TALK_NUM_PREDICT = -1
# November 23 (option B): the most of an earlier answer Talk is given when a question refers back to it.
TALK_EARLIER_CHARS = 4000
# Item 4 (November 22): a question to "you" is searched again with "you" read as Reflecting, and that reading
# joins the results only from this best meaning score. Provisional, measured on 8 questions: questions to
# Reflecting scored 0.638 to 0.730 read that way, off-corpus ones 0.421 and 0.549.
READ_AS_REFLECTING_SCORE = 0.60
# Item 7 (November 23): Talk is given the meaning results within this margin of the best one. Provisional,
# measured on 5 questions: an off-topic section sat 0.117 below the best, kept sections at most 0.079 below.
TALK_MARGIN = 0.10
# The gist (decisions 26 and 35): at most this many earlier questions of the conversation, and this many sentences
# in all, provisional.
GIST_EARLIER_MAX = 3
GIST_MAX_SENTENCES = 5
# How much of each source section an answer carries for Information to show.
SOURCE_EXCERPT_CHARS = 400


if __name__ == "__main__":
    # Print every setting and whether each file it names exists, so the values can be checked by eye.
    for name in sorted(k for k in globals() if k.isupper()):
        value = globals()[name]
        line = "%-18s %s" % (name, value)
        if isinstance(value, str) and value.startswith(HOME + os.sep):
            line += "  [exists]" if os.path.exists(value) else "  [not found]"
        print(line)
