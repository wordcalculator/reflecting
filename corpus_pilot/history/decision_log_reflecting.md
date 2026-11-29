---
document_type: decision_log
stable_id: decision_log_reflecting
trust: claude_draft
status: current
---

# Reflecting Decision Log

## The Charter

- **Decided:** October 12, 2026.
- **Decision:** The Reflecting charter weighs a false acceptance as fifty times more costly than a false refusal, sets no yield target for paraphrase, and lets quote mode cover what paraphrase cannot.
- **Rationale:** A wrong certified sentence damages trust in every other certified sentence, while a refused sentence can always be rewritten or quoted.
- **Rejected alternatives:** A balanced cost between false acceptance and false refusal, and a minimum paraphrase yield.
- **Revisit condition:** Revisit if refusals become so frequent that the corpus cannot be built at all.

## Final Refusals

- **Decided:** October 12, 2026.
- **Decision:** A refusal by the gate is final, and silence or a missing result never counts as a pass.
- **Rationale:** An override path would let a confident person or model certify what the evidence does not support.
- **Rejected alternatives:** A human override prompt, and treating an unrun check as passed.
- **Revisit condition:** None for the principle; the person's remedy is to rewrite, add a source, or attest.

## Narrative Is Attested, Never Certified

- **Decided:** October 2026, chosen as option b.
- **Decision:** Narrative content is recorded only with an explicit narrative origin, as an attested entry, with advisory checks only; only a person can attest it.
- **Rationale:** Narrative checks were measured to be unstable, and a narrative cannot be verified sentence by sentence against a quote.
- **Rejected alternatives:** Certifying narrative on narrative-only checks.
- **Revisit condition:** Revisit if a narrative check is shown to be stable on a held-out sample.

## Faithfulness Checked On Sentence Windows

- **Decided:** October 7, 2026, approved provisionally.
- **Decision:** Faithfulness is judged against windows of one or two source sentences, with names and numbers checked by exact containment.
- **Rationale:** Whole-chunk entailment accepted 0 of 17 verbatim sentences, while sentence windows accepted 17 of 17.
- **Rejected alternatives:** Whole-chunk entailment, and entity checking by embedding similarity, which could not separate true entities from invented ones.
- **Revisit condition:** Revisit if a stronger local checker is shown to beat windows on the same cached claims.

## A Second Independent Judge

- **Decided:** October 2026.
- **Decision:** A paraphrased sentence must be accepted by a second, independent entailment judge before it is certified; a verbatim sentence does not need it.
- **Rationale:** The first judge accepted a fabricated claim in a live run that the second judge refused.
- **Rejected alternatives:** Relying on a single judge.
- **Revisit condition:** Revisit if the two judges are shown to fail on the same cases, which would make the second one redundant.

## Corrections By Supersession

- **Decided:** October 17, 2026.
- **Decision:** A record entry is corrected only by supersession, only within the same class, and every refusal happens before any approval prompt.
- **Rationale:** An append-only record cannot be edited, and asking for approval of a correction that will be refused wastes the person's judgment.
- **Rejected alternatives:** Editing entries in place, and superseding across classes.
- **Revisit condition:** None for the principle.

## Damaged Entries Stay Damaged

- **Decided:** October 22, 2026.
- **Decision:** Supersession refuses an entry that fails hash verification, and a damaged hash is never repaired.
- **Rationale:** Repairing a hash would erase the evidence that the entry changed.
- **Rejected alternatives:** Recomputing hashes for old test entries.
- **Revisit condition:** None.

## Relevance Is Display-Only

- **Decided:** October 26, 2026.
- **Decision:** Relevance is shown to the person on the approval card and never causes a refusal.
- **Rationale:** On fresh questions the relevance judge passed about 70 percent of real answers and about 8 percent of non-answers, which is useful to a person but too weak to block on.
- **Rejected alternatives:** Wiring relevance into the gate as a refusal.
- **Revisit condition:** Revisit if a relevance check is measured to be reliable enough under the charter.

## Strict Negation Parity

- **Decided:** October 26, 2026.
- **Decision:** A sentence and its quote must contain exactly the same number of negation words, and a mismatch is a plain failure, not a fabrication event.
- **Rationale:** Both entailment judges accepted a doubled negation, and a dropped "not" reverses a claim; honest rewordings can also trip the count, so they are not logged as fabrication.
- **Rejected alternatives:** A lenient count with exceptions, and logging every mismatch as fabrication.
- **Revisit condition:** Revisit if strict counting refuses so many honest paraphrases that quote mode cannot cover them.

## An Unscored Trial Is A Failure

- **Decided:** October 26, 2026.
- **Decision:** In multi-trial evaluation, a trial that produced no score counts as a failure, and the number of unscored trials is reported.
- **Rationale:** Dropping unscored trials let one good score out of five recommend certification.
- **Rejected alternatives:** Computing the pass rate over scored trials only.
- **Revisit condition:** None.

## Models Load Offline

- **Decided:** October 26, 2026.
- **Decision:** Model loading runs with network access switched off, and a model is downloaded only by a deliberate, separate command.
- **Rationale:** Loading a cached model was contacting an outside service with no need.
- **Rejected alternatives:** Leaving the check-for-updates behavior on.
- **Revisit condition:** None for the principle.

## Corpus Before More Hardening

- **Decided:** October 26, 2026.
- **Decision:** Further gate hardening is paused so the corpus can be built.
- **Rationale:** The gate can only certify what retrieval provides, and a thin corpus produces refusals or near misses rather than useful answers.
- **Rejected alternatives:** Finishing every planned gate stage first.
- **Revisit condition:** Resume when the corpus pilot has produced and rendered a certified document.

## Change Only When A Better Way Is Decided

- **Decided:** October 26, 2026.
- **Decision:** An established practice is changed only when a better way has been decided, and the change is recorded when it is made.
- **Rationale:** Changes made on impulse lose what earlier work proved.
- **Rejected alternatives:** Changing practice as new ideas arrive.
- **Revisit condition:** None.

## Two Tiers Of Knowledge

- **Decided:** October 26, 2026.
- **Decision:** The reference tier holds sources as written and labelled, and the corpus tier holds documents certified sentence by sentence against the reference tier.
- **Rationale:** Certification needs an honest source to quote, and certified work needs a home where it can be retrieved and rendered.
- **Rejected alternatives:** A corpus of raw sources only, and a corpus of certified documents only.
- **Revisit condition:** Revisit if the two tiers cannot be kept apart in retrieval.

## Corpus Format

- **Decided:** October 26 and 27, 2026.
- **Decision:** Corpus documents are Markdown with minimal front matter, cut into one chunk per section, and retrieved by meaning and keyword together.
- **Rationale:** Size-based chunks mixed sections and lost a coined term in retrieval, while section chunks and keyword search found the right section every time in the pilot.
- **Rejected alternatives:** Plain text with header guessing, size-based chunking, and front matter fields that nothing uses.
- **Revisit condition:** Revisit if section chunks prove too long or too short for retrieval.

## Pilot Records And Certificates

- **Decided:** October 26, 2026.
- **Decision:** The corpus pilot writes its record entries to a scratch copy of the tangle, and each certified document keeps its certificates in a separate file.
- **Rationale:** The permanent record should not hold trial entries, and a separate certificates file keeps the document clean to read and render.
- **Rejected alternatives:** Writing pilot entries to the live tangle, and notes inside the document.
- **Revisit condition:** Move to the live tangle when the first certified document is one Matty is satisfied with.

## Sharing Corpus Material With An Outside Model

- **Decided:** October 27, 2026.
- **Decision:** Sharing corpus files with an outside model, as when Claude drafts corpus documents, is a deliberate exception to sovereignty made by the user and recorded here.
- **Rationale:** The corpus needed drafting help that the local models cannot yet provide.
- **Rejected alternatives:** Writing every document locally by hand.
- **Revisit condition:** Revisit when a local model can draft corpus documents well enough.

## QA Waived For The Baseline Corpus

- **Decided:** October 27, 2026.
- **Decision:** The baseline corpus is drafted by Claude without QA, labelled claude_draft, and tested later through the interface.
- **Rationale:** A baseline is needed to observe the system working, and review is better done through the tool than line by line now.
- **Rejected alternatives:** Reviewing every sentence before saving.
- **Revisit condition:** Each document is reviewed when it is tested through the interface; until then nothing is certified against it.

## Commit Attribution

- **Decided:** October 26, 2026.
- **Decision:** Each commit's co-author line names the model that actually did the work.
- **Rationale:** A fixed trailer naming the wrong model would make the record inaccurate.
- **Rejected alternatives:** Keeping one fixed trailer for consistency.
- **Revisit condition:** None.

## The Final Interface Is PyQt6

- **Decided:** October 28, 2026.
- **Decision:** The final Reflecting interface is a PyQt6 desktop program, and the Flask page on 127.0.0.1:5100 stays as the test bench where each change is tried first.
- **Rationale:** Matty chose PyQt6; Reflector Unified, Harvester and DocDev already ran as PyQt6 programs on this machine, and a desktop program calls Reflecting directly instead of through a web server that any page in the browser could reach.
- **Rejected alternatives:** Keeping the browser page as the final interface.
- **Revisit condition:** Revisit if Reflecting must run on a machine where PyQt6 cannot be installed.

## Collections Follow The Stages Of Trust

- **Decided:** October 28, 2026.
- **Decision:** Qdrant collections are organized by stage (Reference, Drafts, later Certified), and the corpus map's groups (Foundation, Ways of Observing, Fields and Traditions, Making the Corpus) are a filter assigned by the loader from the map.
- **Rationale:** The old collections (academic, craftsman, dev_reference, robotics_education) belonged to the old system, while the stages follow the path a document takes toward certification.
- **Rejected alternatives:** Building the interface on the four old collections.
- **Revisit condition:** Revisit if one stage grows too large to search well.

## Defined Terms Must Appear In The Quote

- **Decided:** October 28, 2026.
- **Decision:** The gate runs a sixth check, key-term containment: any term the glossary defines that appears in a sentence must also appear in its quote, or the sentence is refused; when the glossary cannot be read, the check is not scored and nothing is certifiable.
- **Rationale:** The first test-question run showed a false acceptance: a sentence about the repulsor passed both judges on the attractor's definition, because the two definitions share their wording; the decision on sentence windows promised that names were checked by exact containment, but only numbers were.
- **Rejected alternatives:** Relying on the two judges alone, and recording the false acceptance as an open item without a fix.
- **Revisit condition:** Revisit if the check refuses faithful sentences often enough to block building the corpus, or when a defined term needs an accepted synonym.

## Talk By Default, Inspection By Choice

- **Decided:** November 2, 2026.
- **Decision:** The interface is a conversation by default, and each query carries one setting, How careful (Talk, Careful, For the record), that decides whether the six checks run and whether sentences that pass from a vetted source can be approved into the record; the checks themselves never change, and inspection is never forced.
- **Rationale:** A person cannot vet everything by hand, so a gate on every sentence made Matty the bottleneck; research on cited answers found that people trust citations even when they are random and rarely check them, and that checking costs time without changing what people do, so friction belongs only at the record.
- **Rejected alternatives:** Grading every sentence as certified, supported or unsupported (proposed November 1); a click-to-inspect mark on every sentence; a separate stage choice beside How careful; a presets row repeating the same setting.
- **Revisit condition:** Revisit if Talk answers are mistaken for checked ones in use, or if a check needs to run whatever the setting.

## Each Answer Shows Care, Not A Verdict

- **Decided:** November 2, 2026.
- **Decision:** Under each answer sit two dials shown in bands (Familiarity: how close the question is to the corpus; Source trust: how vetted the sources drawn on are), the How careful setting it ran at, and four warning lights that stay dark unless needed (outside the corpus, web used, nothing vetted behind this, a check did not pass); sources, quotes, checks and what the checks cannot catch sit on a hidden Information page, and Talk answers carry no citations or check marks.
- **Rationale:** A single reliability needle would repeat the October finding that an average lets a strong score hide a weak one; bands avoid false precision; and an answer that looks checked is trusted as checked.
- **Rejected alternatives:** One overall score; precise numbers on the dials; citations inside Talk answers.
- **Revisit condition:** Revisit when real retrieval scores drive the dials and the bands must be set from evidence.

## One Conversation Log For Every Window

- **Decided:** November 2, 2026.
- **Decision:** Every conversation is kept in one append-only log, apart from the certified record; History shows every conversation and how careful each question was set to be; New conversation opens a new window on the same log; Clear empties the screen only.
- **Rationale:** The continuity of working together lives in the record, and separate instances would split it.
- **Rejected alternatives:** Separate instances with logs of their own; a Clear that removes anything from the log.
- **Revisit condition:** Revisit when the log must be searched, or exported as checked material for training a small model.


## The Gist Is Built From Facts, For The Process

- **Decided:** November 2, 2026.
- **Decision:** Before the model answers, a gist is written for that question from the tangle's facts alone (what was asked before, which sources held up or were corrected, which checks refused, what Matty corrected), as plain sentences produced by code; it is written for the process, not shown to the person, always marked as commentary, never built from earlier gists, and never usable as evidence by the gate.
- **Rationale:** On September 7 the tangle was described as becoming the gist that gives assurance, but only while it stays checkable against new evidence; a gist made from gists, or written by a model, would let the system vouch for itself, and the commentary label would wear off as it passed through layers.
- **Rejected alternatives:** A model-written gist; a gist built from earlier gists; a gist shown in the answer; a gist the gate could quote.
- **Revisit condition:** Revisit if a person needs to read the gist, or if plain facts prove too thin to orient the model.

## The Path A Question Takes

- **Decided:** November 2, 2026.
- **Decision:** A question is taken in with its How careful setting, resolved (what is asked, which defined terms, which topic), put to the tangle's facts to build the gist, then to the corpus (and the web, if allowed) for evidence, then to the model with the gist as orientation and the corpus as material; How careful then decides what follows, and only the facts of the exchange go back into the tangle.
- **Rationale:** Matty set the order so the gist comes from facts before the model speaks, and so orientation and evidence are never mixed.
- **Rejected alternatives:** Sending the question straight to the model; letting the gist and the corpus material arrive as one block.
- **Revisit condition:** Revisit if the extra steps make answers too slow on the local machine.

## Web Search Only On Request

- **Decided:** November 2, 2026.
- **Decision:** The web is searched only when Matty allows it, each time, either by the Web switch before asking or by the Search the web for the last question button after a thin answer, which asks for consent and adds the web answer as a new turn; web material is unvetted, so it can be checked but never recorded, and the tangle keeps facts about what was searched and how it fared.
- **Rationale:** The web needs a network that the rest of Reflecting does not, so it follows Reflector's consent-based search; a thin answer is the moment the web is most useful, and asking again should take one deliberate click, not retyping.
- **Rejected alternatives:** Searching the web automatically when the corpus is thin; replacing the first answer with the web answer.
- **Revisit condition:** Revisit if a web source is vetted often enough to deserve a place in the corpus.

## The Gist Is Shown, Then Kept Only As Commentary

- **Decided:** November 5, 2026.
- **Decision:** The gist given to the model for an answer is shown on that answer's Information page, beside the checks and measurements, as part of what the model was given; afterwards the tangle keeps only the facts of the exchange, and the conversation log keeps the gist marked as commentary so it can be shown again from History, but the gist builder never reads it.
- **Rationale:** The person should see what the model was given (PATTERNS: P04, P55, P93), which decision 26 had left out by keeping the gist from the person; and a gist kept as a fact would let later gists be built from judgement rather than facts.
- **Rejected alternatives:** Hiding the gist from the person entirely; keeping the gist in the tangle as a fact; discarding the gist so an old answer cannot show what oriented it.
- **Revisit condition:** Revisit if the gist on the Information page is mistaken for a checked finding.


## Talk Answers Only From What Code Judges Covered

- **Decided:** November 6, 2026.
- **Decision:** In Talk, code decides whether the corpus covers a question: it is covered when the best meaning score is at least 0.30 (provisional) or a keyword hit is on a term the glossary defines. When covered, the model is given those defined-term hits first, then the meaning results of at least 0.30, and asked for one short plain paragraph from them. When not covered, the model is given no corpus material, and code itself opens the answer with "The corpus doesn't cover this. From general knowledge, unchecked:". Keyword hits on ordinary words are not given to Talk; Careful and For the record keep their full search.
- **Rationale:** Three live trials with Mistral on November 6 (tests/trial_talk.py, trial_talk2.py, trial_talk3.py): meaning results alone missed the glossary's definition of the repulsor; keyword hits on ordinary words (blue, keep, apart) brought in unrelated sections and made an off-corpus question look covered; and Mistral could not be relied on to say when the material did not cover a question. Code settles what it can see, as the PATTERNS principles ask, and the model is told what code has settled.
- **Rejected alternatives:** Leaving coverage to the model; giving Talk every keyword hit; giving Talk corpus material for a question the corpus does not cover.
- **Revisit condition:** Revisit when the dial bands are set from evidence, so the 0.30 cut agrees with the Familiarity dial, or if glossary terms prove too narrow a signal for coverage.


## Three Kinds Of Document

- **Decided:** November 6, 2026.
- **Decision:** Reflecting keeps three kinds of document, each in its own stage, so a search never mixes them by accident: corpus documents teach ways to observe and reason and are what answers draw on and what the gate certifies against; data documents hold specific facts and measured values, searched by exact lookup; history documents record what happened, when and why (the handoffs, the decision logs, the review, test results), are dated, and are never rewritten. Both decision logs move out of the corpus into a History stage of their own. When a local model reviews, categorises or summarises documents, code sorts first and the model proposes only for what code cannot place; a summary is commentary that names the documents it came from, is rebuilt from them and never from an earlier summary, and never enters the corpus.
- **Rationale:** The Talk trials of November 6 showed history leaking into answers: two working examples that retell our own repulsor search drew answers away from the glossary's definition, and the decision log, filed in the corpus under Foundation, surfaced as a keyword hit. Matty set on October 27 that facts and status belong in the handoff, not the corpus; this gives that a structure. The rule for summaries extends decision 29 from the gist to every summary.
- **Rejected alternatives:** Keeping the decision logs in the corpus; filtering history out at search time while leaving it filed as corpus; letting a summary be built from earlier summaries.
- **Revisit condition:** Revisit if a document genuinely belongs to two kinds, or if keeping history in its own stage makes questions about the project harder to answer.

## Familiarity And Talk Share One Line, Set From The Question Set

- **Decided:** November 8, 2026.
- **Decision:** Talk's covered score moves from the provisional 0.30 to 0.22, and the Familiarity dial uses the same line: Unfamiliar below 0.22, Partly familiar from 0.22 to below 0.40, Familiar from 0.40. A keyword hit on a term the glossary defines raises the dial to at least Partly familiar, as it already makes Talk call a question covered. All three numbers are provisional.
- **Rationale:** Measured on November 8 after the reload (tests/results/familiarity_20261108.txt): questions the corpus should answer scored 0.300 to 0.753, eighteen of them 0.405 or above; questions it should not answer scored 0.132 to 0.148. R10, asked in everyday words, found the right document at just under 0.30, so the old line called it not covered. One shared line means the dial never says Unfamiliar while Talk answers from the corpus (decisions 24 and 30).
- **Rejected alternatives:** Keeping 0.30; separate lines for Talk and the dial; bands chosen without measuring; a single line with no middle band.
- **Revisit condition:** Revisit when near-miss gap questions are added to the set, since today's four are all general knowledge, or when the drafts are reloaded after the author-mode rewrites.

## How Reflecting Knows: Standing, Not Authority

- **Decided:** November 8, 2026.
- **Decision:** Reflecting produces claims faithful to their sources, each shown with its standing; it never vouches by its own authority. A claim climbs a ladder: drafted, working ground, system-checked, vouched, in the record, and superseded at any level, with the old kept. Code can only narrow, never raise; only a person raises a claim to vouched, per document or section, having seen it in full with the system's evidence beside it. Every vouch carries the voucher's name, the date, the version of the rules it was given under, and, for facts that change, a check-again-by date. The baseline's claude_draft documents are working ground by the recorded waiver; Reference stays drafted until its sources are looked at. Working-ground sentences may be approved into the scratch record only. The Source trust dial shows working ground as its own reading. Changes of standing are kept in the tangle once it is strengthened. Corroboration from outside, the web included, is evidence and never a vouch.
- **Rationale:** The gate checks that a sentence is faithful to its source, not that the source is right, so what a source is worth must be shown and earned. Vouching in bulk would make certified mean "faithful to an unread draft", vouch known faults, and erase the difference the dials exist to show. Recording who vouched, when and under which rules keeps truth relative and open: as the rules change, nothing old is rewritten, and the new rules can ask for a re-check. Today the voucher is Matty; later it could be any user.
- **Rejected alternatives:** Vouching for the whole baseline now; letting code raise standing on strong evidence; vouching from a summary; vouches that never name their voucher or rules; keeping standing in front matter, where it can change without a trace.
- **Revisit condition:** Revisit when a second person vouches, when the source register for outside data is decided (to be decision 34), or if calibration shows the standing a claim shows does not predict how often it proves right.

## The Tangle As A Chain, And Reflecting Self-Contained

- **Decided:** November 8, 2026.
- **Decision:** The record becomes a chain in a new file, tangle/record.db. Each node carries a sequence number and a hash over every fact field and the hash of the node before it; the database refuses UPDATE and DELETE. Every change of state (supersede, label, hide, vouch) is a new node pointing to the one it concerns, and status, lineage and reference counts are worked out from the chain when read. Checking only reads. Purge means hide: the node leaves answers and searches but stays in the chain, with who, when and why. Test nodes are labelled as tests and stay visible, because they show what the system was tested against and the bias behind it. The old tangle/reflecting.db stays where it is as a read-only archive, and its md5 goes into the chain's first node; its 16 nodes are imported keeping their node ids, each with its original hash and whether that hash still matched. Reflecting is self-contained: the running code reads and writes only inside ~/reflecting. Anything from outside is copied in with where it came from and when, and never read live again: Reflector's risk patterns and fabrication events come into the chain as imported nodes, and the originals behind the Reference documents are copied into corpus_pilot/reference/originals with their md5s. Old development scripts that still point outside are moved to an archive folder, not deleted.
- **Rationale:** Decision 33 needs changes of standing kept where they cannot change without a trace, and the old tangle could not promise that: its hash covered only content and payload, nothing refused change, writing a node edited its parents, checking wrote a compromised status, and supersession was an edit outside the hash. The conversation log's design already does what is needed and is tested. Two risk functions and the Reference loader still read Reflector's files live, so Reflecting's answers depended on a system it does not keep.
- **Rejected alternatives:** Patching the old table in place; rewriting the old nodes' history to fit the new chain; dropping the test nodes or the imported Reflector evidence; erasing content as the meaning of purge; keeping live reads of Reflector's files.
- **Revisit condition:** Revisit if erasing content is ever genuinely needed (content would then be stored apart from the chain, with only its hash in it), or if the chain grows too large to verify in full at each check.

## The Gist Is Kept Where The Detail Lies

- **Decided:** November 9, 2026.
- **Decision:** This refines decision 29. The gist is shown to a person only where the detail lies, on Information, marked as commentary, for anyone curious to look; the answer itself never carries the gist. Everything else in decision 29 stands: code builds the gist from the record's facts alone, rebuilds it fresh for each question, never builds it from an earlier gist, and the gate never uses it as evidence.
- **Rationale:** Decision 29 named its own revisit condition, that a person may need to read the gist. A witness nobody can read would be the one part of Reflecting that cannot be checked; placing it on Information lets a person catch it if it ever misleads, while keeping orientation and evidence apart in the answer. Matty set this on November 9: not in the front of the answer, but where the detail lies. The source register for outside data, named as decision 34 in decision 33 and as decision 35 in the plan, becomes decision 36.
- **Rejected alternatives:** Keeping the gist hidden from every person; showing the gist in the answer; showing it unlabelled.
- **Revisit condition:** Revisit if people reading the gist on Information begin to treat it as evidence, or if it is found shaping answers in ways the record cannot explain.

## Reflecting Keeps Its Own Stages

- **Decided:** November 9, 2026.
- **Decision:** This completes decision 34's self-containment. Reflecting's stages (pilot_drafts, pilot_reference and pilot_history) are served by a Qdrant of Reflecting's own, in its own container, pinned to a stated version, with its storage under ~/reflecting and its port open to this machine only. The stages move by snapshot, and they count as moved only when their points match the originals and every suite and the question set pass against them. The pilot collections in Reflector's Qdrant stay untouched until then, and removing them is a separate choice of Matty's. A decision takes its number when it is written, as its place in this log, and no number is reserved in advance.
- **Rationale:** The check of November 9 found Reflecting's code self-contained but its stages stored in Reflector's folder (reflector_unified/qdrant_storage), served by a container shared with four Reflector collections, running an unpinned image and open on every network interface. A store that two systems share lets one system's changes reach the other's answers without a trace. Numbers reserved ahead of time have twice been overtaken (the source register was named decision 34, then 35, then 36), so the source register takes whichever number is next when it is written.
- **Rejected alternatives:** Recording the shared store as an exception; moving the shared container's storage, which would disturb Reflector; rebuilding the stages from the loaders as the move itself, which stays available as a later check that the stages can be rebuilt from Reflecting's files alone.
- **Revisit condition:** Revisit if a second Qdrant proves too heavy for the machine, or if Reflecting and Reflector are ever meant to share material, which would then pass through the record with its standing, not through a shared index.

## A Correction To Decision 35

- **Decided:** November 10, 2026.
- **Decision:** Decision 35's rationale is corrected: the revisit condition it gave to decision 29, that a person may need to read the gist, is decision 26's, and decision 29 had already met it on November 5 by showing the gist on Information. What decision 35 adds stands: the answer itself never carries the gist, and the gist is shown only on Information, marked as commentary. Decisions 26, 29 and 35 together say how the gist is shown; decision 35 stays in the log as written, beside this correction.
- **Rationale:** On November 9 Claude read decision 26 from an older working copy, without decision 29, and named a contradiction between the decision and the handoff that was not there; decision 35 was written on that reading. The log is history and is never rewritten, so an error in it is corrected by a later entry that names it. The lesson for the method: read the log itself before claiming what a decision says.
- **Rejected alternatives:** Editing decision 35; leaving the error unmarked; superseding decision 35 whole, which would discard the part of it that stands.
- **Revisit condition:** Revisit if corrections become frequent enough to need a form of their own in the log.

## The Gate Asks Who A Sentence Is About

- **Decided:** November 15, 2026.
- **Decision:** The gate gains two checks, eight in all, and both are decisive. Subject named: a quote whose subject is only a pronoun (It, They or Its, or This, These, That or Those before a verb) does not say what it is about, so the sentence drawn from it must keep that same pronoun as its subject, or it is refused. Speaker kept: a quote that opens with a speaker's label ("Technician: ...") is a line spoken in a worked example, so the sentence must name that speaker, or it is refused. Each refusal is recorded as a fabrication event. labels.py, the test bench, the contract and the suites now name eight checks, and base/_test_gate6.py holds the cases.
- **Rationale:** On November 15 Careful certified two false sentences: "The corpus has access to current information", from a quote opening "It has access to current information" that describes the council witness, and "The corpus needs actual legal frameworks not just general knowledge", a technician's line in a worked dialogue. Both judges said entailment, because a language-inference model reads a pronoun as anything, and no check asked whose sentence it was. Measured before building: on the day's items the checks did as intended 3 of 3; on 46 real Careful sentences from 22 questions across the corpus they refused none; the live record holds no sentence-and-quote pairs to test against, its seven certified entries being September imports. All 18 suites pass with the record unchanged. Under the charter a false accept costs fifty refusals, so a rare hole that is cheap to close is closed.
- **Rejected alternatives:** Requiring the sentence's subject word anywhere in the quote, which failed its own test because the swapped quote ends "this specific corpus"; giving the check the sentence before the quote so the pronoun can be resolved, kept for later; leaving the holes open as rare.
- **Revisit condition:** Revisit if honest sentences refused by these checks become frequent (a quote opening "This means", or a label such as "Means:" read as a speaker), first by giving the check the sentence before the quote; or if a drafted sentence is found carrying a subject from elsewhere in a quote that names its own.

## Talk's Answers Arrive Whole

- **Decided:** November 22 and 23, 2026.
- **Decision:** Talk has a length limit of its own, TALK_NUM_PREDICT in settings.py, set to -1, which is Ollama's no limit; drafting keeps 200 tokens, the default of _ollama_ask. The model's reply carries Ollama's done_reason, and Talk trims an answer to its last full sentence and adds "(Cut short here: the full answer ran past Talk's length limit.)" only when done_reason is "length"; every other answer is shown whole, exactly as the model gave it. The 900-second timeout stays as the backstop.
- **Rationale:** Matty's testing on November 15 found four long Talk answers cut off mid-sentence by the 200-token cap that Talk shared with drafting. The first fix, on November 22, trimmed every answer that ended without closing punctuation. Matty then lifted Talk's limit ("this is my machine"), and on November 23 the marker appeared on an answer no limit had cut, stating a false cause; the same rule would also drop a last line such as a list item. Ollama on this machine reports done_reason "length" when a limit stops the model and "stop" when the model finishes, confirmed on November 23. The decision log held no reason for the 200 cap, so drafting keeps it until one is measured.
- **Rejected alternatives:** Raising the shared cap for drafting too; trimming every answer that lacks closing punctuation; trimming only while a numeric limit is set, which misses a reply cut by the context window; rewording the marker while still removing the last line.
- **Revisit condition:** Revisit if long Talk answers prove too slow on this machine, if drafting needs a different length, or if Ollama stops reporting done_reason.

## A Question To You Is A Question To Reflecting

- **Decided:** November 22, 2026.
- **Decision:** Meaning search runs every question as asked and, when it holds you, your, yours or yourself, again with those words read as Reflecting. The second reading joins the results only when its best score reaches READ_AS_REFLECTING_SCORE in settings.py, 0.60 (provisional); the two lists then take turns, starting with the one whose best score is higher, so each reading keeps its best sections. Keyword search reads the question as asked.
- **Rationale:** Measured on November 22. As asked, "What are you?" found contemplative attention at 0.227, just over Talk's line, so Talk answered in that document's voice; read as Reflecting, five questions to Reflecting scored 0.638 to 0.730 on Reflecting's own sections. In "How do you observe without concluding?" the word you means anyone, and the Reflecting reading outscored the right answer, 0.669 against 0.631, so keeping the best scores would have pushed the right answer down; taking turns keeps it second. Off-corpus questions read as Reflecting scored 0.421 (a bread recipe) and 0.549 (relativity), both over Talk's line, so the reading needs a line of its own. Live on November 22, "What can you do?" was answered from Reflecting's own sections.
- **Rejected alternatives:** Swapping you for Reflecting always; swapping only in listed phrasings; searching both ways and keeping the best scores; judging coverage on the Reflecting reading.
- **Revisit condition:** Revisit when the gap between 0.549 and 0.638 is measured on more questions, and for questions of the form "what do you know about X", which are read as questions about Reflecting (noted November 23).

## Talk Answers From The Material Only

- **Decided:** November 22 and 23, 2026.
- **Decision:** This changes decision 30's prompt and keeps its rule for coverage. A covered Talk answer comes from the parts of the material that address the question, begins with the answer itself, and, when the question asks for more than the material holds, says what the material covers and ends there (Matty's choice, option A). The gist is given to the model as a note for it alone, kept out of the answer. Neither Talk prompt carries a word limit. The model is given only the meaning results within TALK_MARGIN of the best one, 0.10 in settings.py (provisional); defined-term hits, coverage and the Familiarity dial are judged as before.
- **Rationale:** Measured with service/_measure_talk.py, three questions three times each (docs/talk_measure_before_20261122.json, talk_measure_after_20261122.json and talk_measure_margin_20261123.json). The gist restated as fact fell from 2 of 9 answers to 0. "I" in "What can you do?" fell from 2 of 3 to 0. For relativity, the field observation section was given in 3 of 3 runs until the margin and in 0 of 3 after it, sitting 0.117 below the best while the sections kept for the other questions sat at most 0.079 below theirs; facts from outside the material fell from 3 of 3 to 0 of 3. The prompt lowers the rate and cannot guarantee it: a live answer on November 23 still added special relativity, 1905 and time dilation, and the wording "speak of Reflecting by name" was read as an address ("Reflecting, let's discuss") until it was replaced. The 120- and 80-word limits were exceeded in 5 of 9 answers and no longer fitted Talk's lifted length limit.
- **Rejected alternatives:** The material first, then general knowledge marked by code, which needs a second model call (option B, kept for later); covered answers mixing the two unmarked (option C); fitting the margin before the question of the corpus was settled.
- **Revisit condition:** Revisit if answers from the material alone prove too thin in use (then option B), when the margin is measured on more questions or the corpus grows, and when a code check on the numbers in Talk answers is built (proposed November 23: show when an answer holds a number the material does not).

## The Corpus Stays As It Is For Now

- **Decided:** November 23, 2026.
- **Decision:** Reflecting keeps its present corpus. Importing Reflector's documents (205 files in ~/reflector_unified/knowledge) is set aside, as is a duplicate folder, Reflecting2, to test them in.
- **Rationale:** Matty's Talk questions on November 23 found the corpus thin: "what do you know about philosophy" found no philosophy section, while the two questions about the most common subject need a catalogue answered by code, which no import would provide. Matty proposed importing the prior corpus under a provisional standing treated as certified, noting that its documents were written by an earlier Claude with the same care, used to build working tools for several small models, and reviewed by independent instances. Treating them as certified would change the charter, because only the gate certifies and only a person vouches, while Talk needs no certification and already answers from working ground. A duplicate folder would need its own paths, Qdrant collections, port and record, since the code names ~/reflecting throughout. Matty judged the excursion too complicated for now and chose to work with the present corpus.
- **Rejected alternatives:** A provisional standing that permits live approval; a Reflecting2 copy; leaving the question unrecorded.
- **Revisit condition:** Revisit when the corpus's thinness costs more than an import would; the documents could then enter the Reference stage as working ground, converted to the corpus format, with the documents an earlier QA audit flagged checked first (dialectical_arendt.txt, cut off mid-sentence; rag_api_bridge.txt, a stale port number; javascript_patterns.txt, a localStorage section).

## Questions About The Corpus Are Answered By Code

- **Decided:** November 23, 2026.
- **Decision:** In Talk, a question about the corpus itself is answered by code from a catalogue of the stages, read from Qdrant as they stand when the question is asked: the corpus (Drafts) by topic group, its largest group, the documents with the most sections, the other stages' sizes, and each group's titles. No search runs and no model is asked. The answer opens with "Counted by code from the corpus catalogue, as the stages stand now; no model was asked", carries no sources, is never approvable, and its four lights stay dark, since a count rests on no section's text. A question counts when it names the corpus or its parts (corpus, documents, sections, subjects, topics, groups, stages) and asks to count or list them, or what the corpus covers; a question about what something says or means is left to search. At Careful and For the record a catalogue question still takes the usual path until the two pages are read.
- **Rationale:** On November 22 and 23 Matty asked Talk "what is the most common subject in the corpus" and "what subject occurs the most". No section answers a count over the whole corpus, so Talk answered from the sections on the corpus document standard and on asking good questions. Code settles what it can see, as decision 30 holds. Measured on November 23, the rule recognised 7 of 7 catalogue questions and 0 of 9 ordinary ones once "most" was narrowed to frequency and quantity; "which sections of the gate decision matter most" had been a false catch. Live on November 23 it answered by code: 33 documents in 304 sections, Fields And Traditions the largest group at 15, Corpus Document Standard the document with the most sections at 12.
- **Rejected alternatives:** Leaving such questions to search and the model; counting "most" in every sense; importing a fuller corpus, which would not answer a count (decision 42); answering at Careful and For the record before the pages that show the checks are read.
- **Revisit condition:** Revisit when a catalogue answer leaves out documents tied at its cutoff (found live on November 23: four documents tie at 11 sections and only two were named); when the pages are read and the catalogue can join Careful and For the record; and for questions of the form "does the corpus cover X", which code could answer from the sections closest to X.

## An Earlier Answer Is Given When A Question Refers Back

- **Decided:** November 23, 2026, Matty's choice of option B.
- **Decision:** When a Talk question refers back to an earlier answer, or is a short acknowledgement standing alone, code gives the model the latest earlier answer of the conversation, read from the conversation log and cut to TALK_EARLIER_CHARS in settings.py (4000), marked as an earlier unchecked answer for orientation. It is never evidence and never part of the gist, which decisions 26 and 29 keep to the record's facts. A question that does not refer back is asked exactly as before. The answer carries the earlier answer it was given, and the conversation log keeps which turn it came from.
- **Rationale:** In Matty's offline session of November 23, asked for "a story line for a presentation that models the 6 steps you just identified", Talk had never seen its earlier answer, since the gist carries earlier questions only; it built a story on other steps and said they were the earlier ones, and "really good idea" was then read as a new request. Two closed rules, one for a reference back and one for an acknowledgement standing alone, found the reference in 12 of 12 written questions and flagged 3 of the 85 questions in the scratch log, all three true references; a bare "that" is not counted, because it often points inside the question itself. Live on November 23 the replayed conversation gave turn 2 the answer of turn 1 and turn 3 the answer of turn 2, and "really good idea" was answered as a remark on the story line.
- **Rejected alternatives:** Code saying plainly that Talk does not see its earlier answers (option A); giving every earlier answer to every question, which would carry an earlier error into answers that never asked for it; putting earlier answers into the gist.
- **Revisit condition:** Revisit when a reference back is phrased in a way the rules miss, such as "and the third one?"; when a question presumes something the earlier answer does not hold (found live on November 23: asked for "the 6 steps", the model built six parts although the earlier answer gave its advice in prose); when the Talk page shows the earlier answer on Information; or if an error in an earlier answer is found carried forward.

## Catalogue And Earlier Answers On Both Pages, With A Correction To Decision 43

- **Decided:** November 23, 2026.
- **Decision:** A question about the corpus itself is answered by code at every care level, as decision 43 set for Talk; at Careful and For the record it carries no verdict, so nothing in it is approvable. The Talk page shows a catalogue answer from its text at every care level; its Information says "None: counted by code from the corpus catalogue, not drawn from any section" under Sources and "Not run: a count made by code holds no sentence checked against a quote, so nothing here can be recorded" under Checks, and offers no approval, with the words read from labels.py through /api/wording. Information shows the earlier answer a turn was given (decision 44) under its own heading. The test bench shows an answer with no verdict as a text card. The catalogue names every document tied with the third-ranked one by sections. This also corrects decision 43: its revisit condition says four documents tie at 11 sections, and the count is six (Asking Good Questions, Contemplative Attention, How A Model Observes, Observation In The Arts, Statistical Observation and Vetting And Review), as the catalogue showed once it named every tied document.
- **Rationale:** Reading talk.html and index.html showed that a catalogue answer at Careful or For the record would read "No sentence passed the checks", because the page took such answers from the gate's sentences, and that the test bench would stop on the missing verdict; Information showed the page's own Talk wording for a catalogue answer. Decision 43 had left these for the reading of the pages. The "four" in decision 43 was Claude's inference from two partial lists, written without a count; the log is history, so the error is corrected here and never edited (decision 37). Live on November 23, a catalogue question at Careful was answered at once with the new wording on Information, and Information showed the earlier answer under "The earlier answer". interface/_test_pages.py (8 checks) covers both pages; its first run met the working slot still busy for a moment after an answer is marked ready, so the suite waits for the slot.
- **Rejected alternatives:** Answering catalogue questions in Talk only; writing the new wording into the page itself; editing decision 43.
- **Revisit condition:** Revisit when the Sources shown for a question that refers back are not the sections its answer rests on (found live on November 23: "can you expand on that" listed Reflecting's own sections, found by reading "you" as Reflecting, while the answer rested on the earlier answer); proposed: search a question that refers back with the earlier question's words as well, measured first.

## A Question That Refers Back Is Searched With The Earlier Question

- **Decided:** November 23, 2026, Matty's choice of option C.
- **Decision:** When a Talk question refers back and an earlier answer is given (decision 44), search runs with the earlier question's words, so the sections Talk is given, and Information lists under Sources, are the ones the earlier answer was built from; the follow-up's own words still go to the model as the question. A question that does not refer back is searched with its own words, as before. Information's note on the earlier answer says that the sources were found with the earlier question's words. This settles decision 45's revisit condition.
- **Rationale:** Live on November 23, "can you expand on that" listed Reflecting's own sections, found from its own words through decision 40's reading of "you", while the answer rested on the earlier answer. Measured on four pairs of an earlier question and a follow-up: the follow-up alone missed in all four (Reflecting's own sections, nothing at all, or unrelated sections); the two together pulled in off-topic sections for relativity and lost the glossary for the repulsor; the earlier question alone found the right sections in all four. Live afterwards, "can you expand on that" listed the three Asking Good Questions sections the earlier answer was built from.
- **Rejected alternatives:** Searching with the follow-up alone, as before; searching with the earlier question and the follow-up together.
- **Revisit condition:** Revisit when a follow-up adds a topic of its own, such as "and how does that apply to chemistry", since its new words reach the model but not search; or when a reference back points further back than the latest answer.

## Talk Takes History When It Is The Best Match

- **Decided:** November 24, 2026, Matty's choice of B1 with History leading.
- **Decision:** When Talk is asked with no stage chosen, History's meaning results join Talk's material only when History's best result scores above the best of Drafts and Reference; they are then merged by score, with the usual cap and Talk's margin. History's keyword hits are never taken, since a keyword hit on a defined term is given to the model first. Careful, For the record, a chosen stage and a topic keep to decision 31, which this refines for Talk alone. Information lists History's sections with their stage, History, and their standing, drafted.
- **Rationale:** On November 23 Talk answered why a follow-up is searched with the earlier question's words from three Asking Good Questions sections, while History's own top hit was decision 46 at 0.620. Measured on 14 written questions, History's best scored 0.424 to 0.717 for the six about Reflecting's decisions and 0.111 to 0.284 for the eight others. On the 71 distinct real questions of the conversation log, History competing freely changed two: the question about decision 46, rightly, and "is there one single thread throughout the corpus", where decision 43 pushed out a section of the corpus document standard; with History leading, only the question about decision 46 changed. Live on November 24 that question listed decision 46 alone, from History.
- **Rejected alternatives:** Searching History always, alongside Drafts and Reference; joining History when a question names Reflecting or a decision, a word list that missed the first measured question; History's meaning results competing freely, without leading; leaving Talk without History.
- **Revisit condition:** Revisit when a question about Reflecting is answered from the corpus while History holds the decision behind it, as for "Why did you choose to answer Talk from the material only?", where Reflecting's own Drafts sections scored 0.625 and decision 41 only 0.424; or when a long History chunk keeps a decision below the corpus on its own topic.
