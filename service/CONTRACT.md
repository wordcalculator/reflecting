# Reflecting Service Contract

Drafted November 5, 2026 by Claude for Matty, and kept in line with the code: last brought up to date November 6 after Phase 2, step 4 (Talk). This describes what the service layer offers every front end: the Flask test bench now, the PyQt6 window next, and the later tools. The code is service/core.py, tested by service/_test_service.py; the conversation log is service/convlog.py, tested by service/_test_convlog.py.

## Rules Every Function Keeps

1. The service holds the rules; front ends only display. A refusal is made in the service, so no front end can approve what the gate or the trust rule refused, even if its button is bypassed.
2. No hidden settings. The service is opened with its record, its conversation log and its mode stated explicitly, and never reads a value another module was left holding.
3. Plain data in, plain data out: text, numbers, true or false, lists and named fields, ready to become JSON or to fill a PyQt6 widget.
4. Each refusal has its own name and one plain sentence saying why. Nothing fails silently, and nothing missing counts as a pass.
5. The service writes to the certified record in one place only: approve. It writes to the conversation log in one place only: when an answer finishes.
6. One question is worked on at a time. A second request while one is running is refused as busy, not queued.
7. Model text is returned as plain text; each front end escapes it before showing it.
8. The verdict used for approval is the one the service produced and kept, never one handed back by a front end.

## Opening The Service

open_service(db_path, mode, log_path=None) takes the record's database path, the mode (scratch or live) and, optionally, the conversation log's path; with no log path, the log for the mode is used. It refuses the live record or the live log unless the mode is live, and refuses live mode on any other record or log. These are setup mistakes, not answers to a question, so they are reported as plain errors (ValueError) that stop the program before anything is asked. Built.

## Settings, Wording And Prompts

- service/settings.py: the stages and their collections, the topic groups, the search limits, the scratch and live record and log paths, the glossary path, the drafting model's name (applied to the base when the service opens), the web search address with web switched off, the How careful levels, and Talk's numbers (the covered score of 0.22, shared with the Familiarity dial, and how much material Talk is given) and the dial's upper line of 0.40, all provisional (decision 32). The cleared trust labels stay defined once in maker_core. Built.
- service/labels.py: every word shown to a person: the eight checks' names, the status texts, the How careful descriptions, the dial and light names, what the checks cannot catch, one sentence for each refusal, and code's opening for a Talk answer the corpus does not cover. Built.
- service/prompts.py: every instruction given to a model, in one place. Built for Talk.

## Functions

### info()

Returns the mode, the record's path, the stages and those searched at once, the topic groups, the cleared trust labels, the How careful levels, the wording and the drafting model's name. Reads only. Built.

### explore(question, stage=None, group=None)

Searches without drafting. With a stage, that stage alone; with none, every stage at once (Drafts and Reference; History is searched only when chosen, decision 31), merged by score (the best five meaning results kept, keyword-only results capped at ten), each section carrying its stage; with a topic, Drafts alone. Returns the sections found, each with its title, section, stage, trust label, status, group, meaning score (none for keyword-only), how it was found and its text, plus the counts, the terms used, the Familiarity band, the Source trust reading and the lights, and a note when nothing matched (the search is never widened). Reads only. Refuses: empty_question, question_too_long, unknown_stage, unknown_group, group_needs_drafts, retrieval_failed. Built.

### ask(question, stage=None, group=None, care="record", web=False, conversation_id=None)

Follows the path of decision 27. With no stage, Drafts and Reference are searched together. care is talk, careful or record. The service's default is record, so the test bench, which never names a level, keeps working exactly as before; a front end following decision 23 asks for talk by default.
- talk (decision 30): code judges whether the corpus covers the question (a meaning score of at least 0.22, or a keyword hit on a term the glossary defines). Covered: the model is given those hits first, then the strong meaning results, and answers in one plain paragraph. Not covered: the model is given no corpus material, and code opens the answer with "The corpus doesn't cover this. From general knowledge, unchecked:". No checks run; nothing can be approved.
- careful: search, draft, the eight checks and the trust rule run as for the record, but nothing is ever approvable.
- record: search, draft, the eight checks and the trust rule; sentences that passed and come from a cleared source may be approved.

The answer holds its id, state (working, ready, error, deciding or decided), question, stage, group, care, and: for talk, the text, whether it was covered and the best meaning score; for careful and record, the gate's verdict, the trust row for each sentence and the numbers of the sentences that may be approved (always none for careful). Every answer also holds its Familiarity band (decision 32: high from 0.40, middle from Talk's line of 0.22 or with a defined-term hit, low otherwise), its Source trust reading (decision 33: none, working ground, or low, middle or high by the share of vouched sections it rests on, in thirds: defined-term hits and meaning results at or above Talk's line, never every section a search showed) and the four lights, its conversation id and turn id once logged, and log_error if writing the log failed. A model failure becomes the answer's error. Every answer also lists the sections it drew on (sources), each with its title, section, stage, trust label, an excerpt, and its standing read from the chain: vouched, working ground or drafted; the list is empty while the answer is being worked on.

ask comes in two halves for a front end that must reply at once: start_ask (checks, reserves the working slot or refuses as busy, returns the answer id), finish_ask (does the work, frees the slot, writes the turn to the log, returns the answer); get_answer returns the answer as it stands at any moment.

Refuses: empty_question, question_too_long, unknown_stage, unknown_group, group_needs_drafts, busy, web_disabled, unknown_conversation; an unknown care level is a plain error. Built, except the web (step 7). The gist (step 6, decisions 26, 27, 29, 35 and 37), built November 10: before the model answers, service/gist.py writes plain sentences by code from the record's and the log's facts about the sections the answer rests on and this conversation's earlier questions (corrections, certified entries and whether they were superseded, withdrawn vouches, vouches due, earlier questions on the same sections and how many had a sentence refused, and how many sections are vouched), or "Nothing in the record bears on this question yet." It is capped by GIST_EARLIER_MAX and GIST_MAX_SENTENCES, read only from named facts, never from a turn's gist_commentary or an earlier gist, and the same inputs give the same gist. Every answer carries it, with the turns and record nodes it rests on and its heading for Information; it is never part of the answer's text, never evidence for the gate, and the log keeps it as gist_commentary. Talk's model receives it as orientation; drafting for careful and record does not yet.

### approve(answer_id, items=None)

Writes the chosen sentences to the record; with no items, every sentence is meant. Allowed only for an answer asked for the record and still waiting. Each chosen sentence must have passed the gate and come from a cleared source. Returns the status and the record's node id. Refuses: unknown_answer, not_waiting, not_for_the_record, no_sentences, unknown_sentence, gate_refused, source_not_cleared, certification_failed. A refusal leaves the answer waiting, unchanged. Built.

### reject(answer_id)

Marks the answer decided with nothing written. Refuses: unknown_answer, not_waiting. Built.

### vouch(target, reason, check_again_by=None), withdraw_vouch(target, reason) and vouches()

Decision 33: a person vouches for a section (its chunk id) or a whole document (its stable id). Each vouch and each withdrawal is a node in the chain carrying the voucher's name (VOUCHER in settings), the date, the rules version (RULES_VERSION), the reason and an optional check-again-by date; a vouch past that date lapses and is listed as due. Standing is read from these nodes, never from a document's front matter alone. For the record, live approval needs vouched sources; the scratch record also accepts working ground. Each approval records the voucher's name and the standing of every source it rests on. Refuses: vouch_needs_reason, unknown_section, bad_check_date, not_vouched. Built.

### read_records(limit=50) and verify_record(node_id)

The newest record entries with whether each hash checks out, and the check for one entry (refuses unknown_record). Built. The record is a chain (decision 34): each entry's check covers every field and its link to the entry before, and only reads. Each entry also carries its status (active, superseded or hidden) and its labels, read from the chain.

### history(), read_conversation(conversation_id) and verify_log()

The conversation log (service/convlog.py), kept apart from the record. history lists every conversation, most recently used first, with its first question, start time and number of questions. read_conversation returns its turns in order, each with its kind, time and record of facts (question, care, web, topic, stage, state, answer, coverage, each source's stage, section and trust, and what passed or was refused), or refuses unknown_conversation. verify_log walks the whole chain and reports whether it is intact and, if not, the first turn where it breaks and why. Each turn's hash covers every field and the turn before; the database refuses UPDATE and DELETE; a correction is a new turn; a gist is kept only as commentary. Reading and verifying write nothing. Built.

## Where The Old Server Code Went

| Before, in interface/server.py | Now |
|---|---|
| STAGES, ALL_AT_ONCE_STAGES, GROUPS, GROUPED_STAGES, KEYWORD_LIMIT, SCRATCH_DB, LIVE_DB | settings.py |
| MODE and rt.DB_PATH set in main() | open_service(db_path, mode, log_path) |
| scope_error, the length check in read_scope | the refusals of explore and ask |
| search, explore | explore |
| work (search, draft, gate, trust) | ask |
| apply_trust, approvable_items, approvable, selected_verdict | inside ask and approve |
| the refusal rules in api_decide | approve |
| the query and hash check in api_records | read_records, verify_record |
| DRAFTS, DRAFTS_LOCK and public_view | the service's answers and get_answer; the page renames answer_id to draft_id |
| WORK_LOCK | the service's working slot; server.py keeps the name as a pass-through for interface/_test_explore.py |
| CHECK_LABELS and STATUS_TEXT in index.html | labels.py; the page still carries its own copy until it reads the wording from the service |

What stays in server.py: Flask, the address and port, the routes, checking the shape of a request body, turning refusals into status codes, starting finish_ask in a background thread, and main(), which opens the service explicitly. Loaded without main(), as the tests load it, it opens on the record rt.DB_PATH names, replacing the live record with the scratch record unless live mode was chosen. The test bench always gives a stage and asks for the record, so it behaves exactly as before: interface tests identical to their baseline, 47 of 47, after every step.

## Not Decided Here

Any change to the Familiarity lines once near-miss gap questions are measured, the Source trust thirds once vouching begins, the gist's exact sentences, the web adapter's details, and the PyQt6 window's own layout.
