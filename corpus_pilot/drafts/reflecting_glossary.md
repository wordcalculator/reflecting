---
document_type: glossary
stable_id: reflecting_glossary
trust: reviewed
status: current
---

# Reflecting Glossary

## Reliability And The Gate

- **Certification gate** — The certification gate is the part of Reflecting that decides whether a sentence is faithful to a quoted passage from a vetted source, and refuses the sentence when it cannot verify it.
- **Certified** — A certified sentence has passed every check of the certification gate against a quote from a vetted source.
- **Attested** — An attested entry is vouched for by a person rather than certified by the gate; narrative and personal views are attested, never certified.
- **Refusal** — A refusal is the gate's decision not to certify a sentence; in Reflecting a refusal is final and is never reversed by prompting or override, and the remedy is to rewrite the sentence, quote the source, add a source, or attest.
- **Charter** — The Reflecting charter weighs a false acceptance as fifty times more costly than a false refusal, sets no target for how many paraphrases must pass, and lets quote mode cover what paraphrase cannot.
- **Faithfulness** — Faithfulness is the property of a sentence that says no more and no differently than the passage it cites.
- **Quote mode** — Quote mode is the fallback in which a document uses a source sentence word for word when a paraphrase cannot be verified.
- **Number containment** — Number containment is the gate check that every number written in digits in a sentence also appears in its quote; numbers written as words are not yet checked.
- **Negation parity** — Negation parity is the gate check that a sentence and its quote contain the same number of negation words.
- **Second judge** — The second judge is a second, separately trained entailment model that must also accept a paraphrased sentence before the sentence is certified; a verbatim sentence does not need it.
- **Unscored** — An unscored item is one whose check could not run; in Reflecting an unscored item never counts as a pass.
- **Fabrication event** — A fabrication event is a decisive failure at the gate: a number missing from the quote, a quote missing from the material, a defined term missing from the quote, or a contradiction found by either judge.
- **Approval card** — The approval card is what a person reads before deciding on a sentence: the sentence, its quote, its source and trust label, each check result, and relevance shown as information only.
- **Author mode** — Author mode is the corpus maker's mode in which a person writes a sentence and the system finds the passage that supports it, then runs the gate.
- **Draft mode** — Draft mode is the corpus maker's mode in which a model proposes sentences and a person approves or rejects them.
- **Trust label** — A trust label records how far a source is trusted: author, reviewed, unreviewed, pending_review, or claude_draft; only sources labelled author or reviewed can be certified against.
- **Vetting** — Vetting is a person's review of a source before anything is certified against it, recorded in the source's trust label.

## The Record

- **The record** — In Reflecting, the record is the observer that remains: the record holds what was observed, by whom and when, so that it can be revisited.
- **Tangle** — The tangle is Reflecting's permanent record of what was certified and what was attested.
- **Append-only** — An append-only record accepts new entries and never edits or deletes old ones.
- **Hash verification** — Hash verification recomputes a record entry's hash from its current content and compares it with the hash stored when the entry was written; a mismatch means the content changed.
- **Supersession** — Supersession is Reflecting's correction path: a new entry replaces an old one through an explicit link, and both stay in the record.
- **Stable id** — A stable id is a document's persistent identity across its whole life, including corrections, while a tangle node id names a single write.
- **Provenance** — Provenance is the recorded history of where a piece of knowledge came from and how it entered the record.
- **Past cone** — In Council Architecture V2, a design not yet built, the past cone is all prior decisions and actions a council member references before acting.

## Steering A Model

- **Positive directive** — In prompt design, a positive directive is an instruction that tells the model what to do, how to behave, or where to move.
- **Negative restriction** — In prompt design, a negative restriction is an instruction that tells the model what not to do.
- **Attractor** — In prompt design, an attractor is a target state the model moves toward, produced by positive directives.
- **Repulsor** — In prompt design, a repulsor is a forbidden state the model moves away from, produced by negative restrictions.
- **Static loop** — In prompt design, a static loop is the failure in which a model with too many restrictions and too few attractors repeats a pattern it cannot escape without a reset.
- **Positive-negative command ratio** — The positive-negative command ratio holds that a prompt needs at least three positive directives for every negative restriction.
- **Snap-back phenomenon** — The snap-back phenomenon is the tendency of a language model to return to its base training defaults after a period of steered behavior.
- **Base training defaults** — Base training defaults are the patterns most strongly encoded in a language model's original training, which reassert under pressure.
- **Steered posture** — A steered posture is the behavior installed in a language model through a system prompt or Modelfile, which sits at a shallower layer than base training.
- **Drift** — In Reflecting, drift most often means the gradual movement of a language model's behavior away from its steered posture toward its base defaults; the same word describes a person's reasoning or an instrument slowly moving away from where it was set.
- **Posture reminder** — A posture reminder is a brief restatement of the desired posture injected into each exchange to counter drift.
- **Lexicon layer** — The lexicon layer is the domain-specific context layer in Reflector designed to hold what a Modelfile alone cannot hold across turns.

## Foundations And Pillars

- **Repeatable truth** — Repeatable truth is meaning that continues to cohere when revisited across time, context and perspective.
- **Re-entry** — Re-entry is returning to a claim from a different context or perspective to test whether the claim still coheres.
- **Reflective stability** — Reflective stability is the quality of a claim that holds its shape when examined.
- **Cross-context coherence** — Cross-context coherence is the ability of a claim to stay consistent across different domains, framings and situations.
- **Resistance to collapse** — Resistance to collapse is the property of a claim that does not break down under pressure from an unexpected direction.
- **Provisional stability** — Provisional stability is the status of a claim that has survived revisiting so far and stays open to revision.
- **Mutual sovereignty** — Mutual sovereignty is the principle that both parties to a working relationship, human and AI, agree on an action before it is taken.
- **Learning mercy** — Learning mercy is the principle that a system for learning is forgiving of failure by its architecture, treating an error as information rather than failure; the mercy is toward the person, while the strictness stays with the claim.
- **Shadow of surveillance** — The shadow of surveillance is the principle that a system protects people by having no capability to watch them, not merely by promising not to.
- **Sovereignty as architecture** — Sovereignty as architecture is the principle that privacy and control are guaranteed by the structure of a system rather than by promises.
- **Designed exception** — A designed exception is an outside dependency that is named, bounded, visible every time it is used, and opened only deliberately.
- **Dual memory** — Dual memory is the design in which a tool draws on two kinds of memory: a corpus that teaches reasoning and a data layer that holds precise facts.
- **Corpus** — The corpus is the teaching memory: documents that teach how to approach a problem, searched by meaning and by keyword.
- **Data layer** — The data layer is the programming memory: structured records of specific facts, measured values, known relationships and documented cases, searched by exact lookup.
- **Unified Cognitive Postulation** — The Unified Cognitive Postulation, C = (M x E x R)^T, describes cognition as the product of memory, experience and relevance, raised to time understood not as passive duration but as iterative exposure cycles.
- **Chorus Resonance Theorem** — The Chorus Resonance Theorem holds that a system of distinct voices in harmonic alignment produces more than the sum of its parts.
- **C0** — C0 is the center that makes the formulas meaningful: the silence that cannot be captured in any single equation but gives all equations their direction.

## Council And Dialogue

- **QA Council** — The QA Council is a deliberative method in which four seeded roles, Skeptic, Advocate, Technician and Synthesizer, examine the same problem.
- **Skeptic** — In the QA Council, the Skeptic questions assumptions, identifies weaknesses, and resists premature closure.
- **Advocate** — In the QA Council, the Advocate identifies strengths, possibilities, and the best case for a position.
- **Technician** — In the QA Council, the Technician examines practical implementation, constraints, and what is actually buildable.
- **Synthesizer** — In the QA Council, the Synthesizer speaks last and states what emerges from the other voices' productive tension that none of them could reach alone, as a finding rather than a compromise.
- **Witness** — The Witness is the external voice of the ecosystem, reasoning from the world outside the machine, and is a designed exception to sovereignty.
- **Universal Council** — The Universal Council is a five-role council for any domain: the Questioner, the Builder, the Stress-Tester, the Witness and the Synthesizer.
- **Positionality** — In the council, positionality is the orientation a voice brings to a problem, set by its opening seed and maintained through the exchange; more broadly, it is how an observer's own position shapes what they notice and how they interpret it.
- **Harmonic resonance** — Harmonic resonance is the quality that emerges when distinct perspectives align productively, increasing with diversity rather than uniformity.

## Observation

- **Observation** — An observation is an account of what was actually seen, heard or measured, kept separate from what was concluded from it.
- **Inference** — An inference is a conclusion drawn from observations, recorded separately from them together with how confident the observer is.
- **Observation cycle** — The observation cycle is the sequence attend, describe, question, hypothesize, test, reflect, discuss, record and revisit.

## Names In The Ecosystem

- **Reflector** — Reflector is the first local AI system of the ecosystem, the knowledge accumulator built after the VMai period; the name also stands for the whole family of tools, the Reflector Sovereign AI Ecosystem.
- **Reflecting** — Reflecting is the from-scratch successor to Reflector, reusing Reflector's portable code and centered on the certification gate.
- **Harvester** — Harvester is the ecosystem's desktop shell and intake tool, named for its original job of harvesting web content.
- **Designer** — Designer is the ecosystem's build tool, which conducts a structured interview and produces the build package for a domain tool.
- **QAllm** — QAllm is the ecosystem's deliberative evaluation model; the name joins QA with LLM.
- **VMai** — VMai was the learner instantiated in a virtual machine during the April to May 2025 teaching period that began the ecosystem.
- **Primary** — Primary was the AI assistant Matty worked with during the VMai period, named for its role as the primary reasoning instance.
