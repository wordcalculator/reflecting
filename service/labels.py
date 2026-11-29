"""Reflecting service wording: the one place where the words shown to a person are kept.
The test bench and the PyQt6 window both read from here, so they always say the same thing.
Messages the test bench already shows are copied word for word, so its tests keep passing."""

# Plain names for the gate's eight checks, keyed by the names the gate reports in checks_run.
CHECK_LABELS = {
    "quote_in_material": "quote found",
    "quote_entails_sentence": "first judge",
    "second_judge_entails": "second judge",
    "number_containment": "numbers",
    "negation_parity": "negation",
    "key_term_containment": "key terms",
    "quote_subject_named": "subject named",
    "speaker_kept": "speaker kept",
}

# What each verdict status means, shown beside the badge.
STATUS_TEXT = {
    "certifiable": "CERTIFIABLE - every check that ran passed",
    "refused": "REFUSED - no override",
    "insufficient_checks": "INSUFFICIENT CHECKS - nothing could be compared",
}

# Shown under every verdict, so passing is never read as proof.
PASSING_IS_NOT_TRUTH = ("Passing these checks means each sentence is supported by the source it cites, "
                        "within the checks listed. It does not establish that the text is true.")

# The How careful levels: the name on the button and what the level does, shown before asking.
CARE = {
    "talk": ("Talk", "Talk: a conversation. Nothing is checked and nothing can be recorded."),
    "careful": ("Careful", "Careful: the eight checks run on this answer. Results go to Information; nothing is recorded."),
    "record": ("For the record", "For the record: checks run, and sentences that pass from a vetted source can be "
                                 "approved into the record. You choose; nothing is written without your approval."),
}

# The two dials and their bands.
DIALS = {"familiarity": "Familiarity", "source_trust": "Source trust"}
BANDS = {"low": "Low", "middle": "Middle", "high": "High", "none": "None", "working_ground": "Working ground"}
# The three standings a source can have (decision 33), as a person reads them on Information.
STANDING = {"vouched": "Vouched", "working_ground": "Working ground", "drafted": "Drafted"}

# The four warning lights, which stay dark unless something needs attention.
LIGHTS = {
    "outside_corpus": "Outside the corpus",
    "web_used": "Web used",
    "nothing_vetted": "Nothing vetted behind this",
    "check_failed": "A check did not pass",
}

# What the checks cannot catch, listed on every Information page.
LIMITS = [
    "Numbers written as words are not checked; only digits are.",
    "Negation counting refuses some honest rewordings.",
    "A sentence combining two definitions is refused, because one quote cannot carry both terms.",
    "A quote whose subject is only a pronoun (It, They, This means) refuses any sentence that names a "
    "subject, even when the name is right.",
    "Most of the corpus is still a Claude draft; only the glossary is vetted.",
]

# One plain sentence for each refusal named in service/CONTRACT.md. A %s is filled in when the refusal is made.
REFUSALS = {
    "empty_question": "the question must be 1 to 500 characters",
    "question_too_long": "the question must be 1 to 500 characters",
    "unknown_stage": "unknown stage",
    "unknown_group": "unknown group",
    "group_needs_drafts": "groups apply to the Drafts stage only",
    "busy": "busy: another question is still being worked on",
    "web_disabled": "web search is switched off in the settings",
    "model_unavailable": "the drafting model could not be reached: %s",
    "retrieval_failed": "retrieval failed: %s",
    "unknown_answer": "unknown draft",
    "not_for_the_record": "this answer was not asked for the record, so it cannot be approved",
    "not_waiting": "this draft is not waiting for a decision",
    "no_sentences": "this draft has no sentences to approve",
    "unknown_sentence": "unknown sentence number",
    "gate_refused": "a refused sentence cannot be approved: %s",
    "source_not_cleared": "a source behind sentence %s is not cleared: it must be vouched for first (the scratch record also accepts working ground)",
    "vouch_needs_reason": "a vouch, or taking one back, needs a reason",
    "unknown_section": "unknown section or document: %s",
    "bad_check_date": "the check-again-by date must be a date after today, written YYYY-MM-DD",
    "not_vouched": "%s has no vouch to take back",
    "certification_failed": "certification failed: %s",
    "unknown_record": "unknown record",
    "unknown_conversation": "unknown conversation",
}

# Code's own opening for a Talk answer the corpus does not cover (decision 30).
NOT_COVERED_OPENING = "The corpus doesn't cover this. From general knowledge, unchecked: "

# Code's own closing for a Talk answer the length limit cut off: the answer is trimmed to its last complete
# sentence and this is added, so an answer never ends mid-word.
TALK_CUT_SHORT = "(Cut short here: the full answer ran past Talk's length limit.)"

# Item 5 (November 23): the catalogue answer, written by code for a question about the corpus itself.
CATALOGUE_OPENING = "Counted by code from the corpus catalogue, as the stages stand now; no model was asked. "
CATALOGUE_CORPUS = "The corpus (Drafts) holds %s in %s, in %s: %s."
CATALOGUE_LARGEST = "By topic group, the largest is %s, with %s."
CATALOGUE_LARGEST_TIED = "By topic group, the largest are %s, with %s each."
CATALOGUE_MOST_SECTIONS = "The documents with the most sections are %s."
CATALOGUE_OTHER_STAGES = "Beside the corpus, %s."
CATALOGUE_GROUP_LINE = "%s: %s."

# What Information says for a catalogue answer and for an earlier answer (November 23), read by the Talk page.
CATALOGUE_SOURCES = "None: counted by code from the corpus catalogue, not drawn from any section."
CATALOGUE_CHECKS = "Not run: a count made by code holds no sentence checked against a quote, so nothing here can be recorded."
EARLIER_HEADING = "The earlier answer"
EARLIER_NOTE = ("The question refers back, so the sources above were found with the earlier question's words, and "
                "the model was given this earlier answer of the conversation: unchecked, for orientation, never "
                "evidence.")

# The note shown when a search finds nothing; the search is never widened.
NOTHING_MATCHED = "Nothing in %s matched. The search was not widened."

# The gist (decisions 26, 29 and 35): the heading it is shown under on Information, and the sentences code
# writes from the record's and the log's facts. A %s or %d is filled in from those facts.
GIST_HEADING = "What the model was told before answering: commentary from the record, not evidence"
GIST_HEADING_NOT_GIVEN = ("What the record says about this question: commentary, not evidence. "
                          "Not yet given to the drafting model.")
GIST_NOTHING_YET = "Nothing in the record bears on this question yet."
GIST_CORRECTIONS = "Corrections made to earlier answers on these sections: %d."
GIST_ENTRIES = "Entries in the record resting on these sections: %d, of which %d were later superseded."
GIST_WITHDRAWN = "The vouch on %s was withdrawn, with the reason: %s"
GIST_DUE = "The vouch on %s is due for a check."
GIST_SAME_SECTIONS = "Earlier questions drawing on the same sections: %d; in %d of them the checks refused a sentence."
GIST_ASKED_HERE = "Asked earlier in this conversation: \"%s\""
GIST_VOUCHED = "Sections behind this answer vouched for: %d of %d, by %s."


def refusal_text(name, detail=None):
    """The plain sentence for a refusal, with its detail filled in when the sentence has a place for one."""
    text = REFUSALS[name]
    return text % (detail,) if "%s" in text else text


if __name__ == "__main__":
    # Confirm every refusal the contract names has a sentence, then print them for reading by eye.
    contract = ["empty_question", "question_too_long", "unknown_stage", "unknown_group", "group_needs_drafts",
                "busy", "web_disabled", "model_unavailable", "retrieval_failed", "unknown_answer",
                "not_for_the_record", "not_waiting", "no_sentences", "unknown_sentence", "gate_refused",
                "source_not_cleared", "certification_failed", "unknown_record", "unknown_conversation"]
    missing = [n for n in contract if n not in REFUSALS]
    extra = [n for n in REFUSALS if n not in contract]
    print("refusals: %d of %d have a sentence | missing: %s | not in contract: %s"
          % (len(contract) - len(missing), len(contract), missing or "none", extra or "none"))
    print("checks labelled: %d | care levels: %d | lights: %d | limits: %d"
          % (len(CHECK_LABELS), len(CARE), len(LIGHTS), len(LIMITS)))
    print("example: " + refusal_text("gate_refused", [2, 3]))
