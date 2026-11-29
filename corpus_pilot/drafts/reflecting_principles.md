---
document_type: root
stable_id: reflecting_principles
trust: claude_draft
status: current
---

# Reflecting: Principles As They Stand

## What It Is

Reflecting is a sovereign local AI system built to make small language models reliable for specific tasks.

Reflecting treats a language model as a capable writer whose claims must each be checked against evidence before they are trusted.

The Reflecting gate certifies a sentence only when the sentence is faithful to a quoted passage from a vetted source.

The Reflecting gate refuses a sentence it cannot verify, and a refusal is final.

In Reflecting, silence or a missing result never counts as a pass.

The Reflecting charter weighs a false acceptance as fifty times more costly than a false refusal.

Reflecting keeps a permanent, append-only, hash-verified record of what was certified and what was attested, called the tangle.

Reflecting separates the intelligence from the memory: the model is replaceable, and the corpus is the durable knowledge the model reasons from.

This document states the principles Reflecting follows now; the history of how they were reached is kept in the history documents.

## Characteristic Move

Reflecting asks of every claim: which passage in a vetted source supports this claim, and does the claim still hold when checked again from a different angle?

When no passage supports a claim, Reflecting says so plainly instead of producing an answer that only sounds right.

## Repeatable Truth

Repeatable truth is the test Reflecting applies to knowledge: a claim earns trust by holding when it is revisited across time, context and perspective.

Repeatable truth has four tests: re-entry, reflective stability, cross-context coherence, and resistance to collapse.

A claim that collapses when revisited was not yet true, only convenient.

A claim that has survived revisiting so far holds provisional stability and stays open to revision.

The Reflecting gate applies repeatable truth mechanically: each sentence is checked against its quote by more than one independent means before it is certified.

## Sovereignty As Architecture

Sovereignty as architecture means that privacy and control are guaranteed by the structure of the system rather than by promises.

The core components of Reflecting run on the user's own hardware.

Sovereignty as architecture asks of every component whether it requires a network call, an external service, or a third party's continued cooperation.

A component that depends on an outside service is replaced with a local one, unless it is a designed exception.

A designed exception is named, bounded, visible to the user every time it is used, and opened only deliberately.

The Witness is a designed exception: Witness queries go to an outside service, while corpus content, tangle records and tool data stay on the machine.

Sharing corpus material with an outside model, as when Claude drafts corpus documents, is a deliberate exception made by the user and recorded as such.

A Reflecting principle names the requirement rather than the tool, so the principle stays true when a tool is replaced.

## Mercy Toward The Person, Strictness Toward The Claim

Learning mercy is the principle that a system for learning should be forgiving of failure by its architecture.

In Reflecting, mercy applies to the person and strictness applies to the claim.

When the gate refuses a sentence, the person can rewrite the sentence, add a better source, or record the sentence as their own attested view.

A refused sentence is never certified by prompting, override or repetition.

Every change in Reflecting can be undone, and corrections are made by supersession rather than deletion.

A tool built on Reflecting names a gap in its knowledge honestly and keeps the conversation open, instead of closing it with a bare error.

## Mechanical Checks Before Model Judgment

Reflecting checks mechanically whatever can be checked mechanically, and reserves model judgment for what genuinely needs it.

A language model's confidence is not correlated with its accuracy, so Reflecting never treats a confident answer as a correct one.

When a prompt fix keeps failing in new ways, Reflecting moves the fix up a level, usually from prompt wording to a mechanical check.

Model judgment varies from run to run, and Reflecting says so wherever a model's judgment is shown.

A signal too unreliable to block on is shown to the person rather than used to refuse.

## Teaching And Programming

Reflecting draws on two kinds of memory: the corpus, which teaches reasoning, and the data layer, which holds precise facts.

The corpus teaches how to approach a problem and is searched by meaning.

The data layer records specific values and is searched by exact lookup, returning nothing when it holds nothing.

Reflecting keeps reasoning in the corpus and precise facts in the data layer, so each is checked in the way that suits it.

When the corpus and the data layer disagree, Reflecting presents both versions and the likely reason they differ.

When neither the corpus nor the data layer holds an answer, Reflecting says the question is outside its current knowledge.

## Steering A Model

The positive-negative command ratio holds that a prompt needs at least three positive directives for every negative restriction.

A positive directive tells the model where to go, and a negative restriction tells the model only where not to go.

The snap-back phenomenon is the tendency of a language model to return to its base training defaults after a period of steered behavior.

Snap-back is managed, not eliminated: Reflecting watches for drift and corrects it in the architecture rather than relying on a stronger prompt.

## Trust Is Earned And Recorded

In Reflecting, quality is earned through evaluation rather than claimed through declaration.

In Reflecting, the record is the observer that remains: the record holds what was observed, by whom and when, so that it can be revisited.

A person vets a source before anything is certified against it, and the source's trust label records that decision.

A certified document keeps the quote and source behind each sentence, so any sentence can be traced to its evidence.

Reflecting records each decision with its reasons, the alternatives rejected, and what would cause the decision to be revisited.

Reflecting changes an established practice only when a better way has been decided, and records the change when it is made.

History documents are kept as history; only what is pertinent now serves as guidance.

## Working Example

A person in author mode writes: "The Witness stores all corpus content on Anthropic servers."

The corpus maker finds the closest passage in the Witness design document, and both judges find that the passage contradicts the sentence, so the gate refuses it.

The approval card shows the refusal, the passage, and each check that ran.

The person rereads the Witness design, sees that corpus content never leaves the machine, and rewrites the sentence: "Witness queries go to the Anthropic API, while corpus content stays on the machine."

The rewritten sentence goes through the same checks, and if it passes and its source has been vetted, it is certified with its quote kept beside it.

The refusal did not bend, and the person was never left stuck.
