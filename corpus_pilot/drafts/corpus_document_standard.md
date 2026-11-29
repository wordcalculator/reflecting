---
document_type: standard
stable_id: corpus_document_standard
trust: claude_draft
status: current
---

# Corpus Document Standard

## What It Is

The corpus document standard states how a Reflecting corpus document is written, labelled, checked and stored.

The standard exists so that every corpus document can be retrieved by section, quoted sentence by sentence, and certified or attested by the Reflecting gate.

A corpus document teaches a way of considering and observing; precise facts belong in the data layer, the decision log or the handoff.

## Characteristic Move

The corpus document standard asks of every document: can each section be found on its own, can each sentence be quoted and checked on its own, and does the label say honestly how far the document can be trusted?

## Document Types

A root document is the entry point for a domain, and states the principles every other document in the domain serves.

A reasoning document teaches one way of considering or observing.

A glossary defines terms, one term per line.

A decision log records decisions, each with the date, the decision, the rationale, the rejected alternatives and the revisit condition.

A standard states how a kind of work is done, as this document does.

Handoffs, decision logs and test results are history documents, not corpus documents, and are kept in their own History stage.

## Front Matter

Every corpus document begins with front matter between two lines of three dashes.

The front matter holds only fields that something in Reflecting uses: document_type, stable_id, trust and status.

A reference-tier copy of an original file also holds source_file, which names the original that the copy is checked against word for word.

The stable_id matches the file name without its extension, uses lowercase letters and underscores, and never changes during the document's life.

The status field records whether the content describes what exists now, a plan, or an idea, so that a plan is never presented as a fact.

## Writing Sentences

Each section begins with a heading of two hash marks, and each section holds one idea, because retrieval cuts documents at those headings.

Each paragraph is a single line, so that every sentence can be found and quoted whole.

Each sentence names its own subject instead of relying on a pronoun such as "it", because sentences are judged one at a time.

Each sentence makes one claim where practical, because the gate certifies or refuses a sentence as a whole.

Each definition includes the words of its field, such as "in prompt design", because retrieval depends on those context words to find a coined term.

## Required Sections

A reasoning document contains What It Is, Characteristic Move, Core Vocabulary, Working Example, and What This Method Gives The Record.

A reasoning document may add sections between Characteristic Move and Core Vocabulary for the main parts of its subject.

The Working Example shows the method applied to one case, and is attested rather than certified.

A Working Example that did not happen is labelled as illustrative in its first sentence.

A Working Example takes its case from ordinary life or from the document's own field, never from the making or testing of Reflecting; the project's history belongs in the handoffs and the decision logs.

A term the glossary defines is used only where it belongs to the document's own subject, never as a passing example.

No test question, nor a close rewording of one, appears in any corpus document.

The final section of a reasoning document states what the method contributes to the record that another method does not.

## Trust Labels

The trust label author means the document is Matty's own and he stands behind it.

The trust label reviewed means a person has read the document and accepts it as a source.

The trust label unreviewed means the document is not ready to be used as a source.

The trust label pending_review means the document is waiting for a person to vet it.

The trust label claude_draft means Claude drafted the document and it has not yet been tested or reviewed.

Only a source labelled author or reviewed can be used to certify a sentence.

## How A Document Is Made

The topic is chosen and the sources for it are gathered into the reference tier, each with a trust label.

A person vets each source before anything is certified against it.

Each section is written in author mode, where a person writes and the system finds the supporting passage, or in draft mode, where a model proposes and a person decides.

Each factual sentence goes through the gate against a quote from a vetted source, and a refused sentence is rewritten, given a better source, quoted word for word, or attested as the person's own view.

The finished document is approved by a person, written to disk with a read-back check, and stored with its certificates in a separate file.

The document is recorded in the tangle and loaded into the corpus-tier collection, where it can be retrieved and rendered.

## Correcting A Document

A corpus document is corrected by supersession: a new version replaces the old one through an explicit link, and both stay in the record.

A correction keeps the same stable_id, so the document's identity survives the change.

## Core Vocabulary

- **Front matter** — Front matter is the block of labelled fields at the top of a corpus document, between two lines of three dashes.
- **Document type** — The document type, in a corpus document's front matter, names whether the document is a root, reasoning, glossary, decision log or standard.
- **Stable id** — The stable id, in a corpus document's front matter, is the document's permanent identity, matching its file name.
- **Section chunk** — A section chunk is one section of a corpus document, stored and retrieved as a unit.
- **Quotable sentence** — A quotable sentence is a sentence that names its own subject and can be checked on its own against a quote.
- **Attested working example** — An attested working example is a worked case vouched for by a person, never certified by the gate.
- **Trust label** — A trust label, in a corpus document's front matter, records how far the document can be trusted as a source.

## Working Example

An illustrative case: a volunteer wrote a one-page guide to a park's riverside trail for the visitor centre.

Each sentence stated one thing a walker could check on the trail, such as where the path floods after rain.

The guide was given its front matter and required sections, and its trust was labelled unreviewed, because no ranger had read it yet.

Its sections were counted by a short check rather than by reading, and the count matched the plan.

A ranger then walked the trail with the guide and found one sentence wrong: the footbridge had been moved upstream.

The wrong sentence was not erased; a corrected guide superseded the first, which was kept, and the new guide was labelled reviewed.

## What This Standard Gives The Record

The corpus document standard gives the record documents that can be retrieved by section, checked sentence by sentence, and traced to their sources.

A record built to one standard lets a later reader, or a later model, know exactly how each document was made and how far to trust it.
