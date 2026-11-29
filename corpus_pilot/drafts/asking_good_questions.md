---
document_type: standard
stable_id: asking_good_questions
trust: claude_draft
status: current
---

# Asking Good Questions

## What It Is

Asking good questions is the practice of wording a question so that Reflecting's retrieval finds the passage that answers it.

Retrieval compares the meaning of a question with the meaning of each corpus section, and adds sections that contain rare words from the question.

The wording of a question changes which sections retrieval returns, so a well-worded question is the first step toward a good answer.

## Characteristic Move

Asking a good question asks of the question itself: does it name its subject, carry the words of its field, and ask one thing?

## Keep The Field's Words

A question keeps the words of its field, such as "in woodworking" or "in a 1934 stucco house", because those words tell retrieval where to look.

A coined term, a word a project has invented for itself, may be unknown to the embedding model, so the surrounding field words carry the match.

Shortening a question by removing its context words can make retrieval worse rather than better.

## Name The Subject

A question names its subject in full instead of using "it" or "that", because retrieval reads each question on its own.

A question that depends on an earlier question should repeat the subject from the earlier question.

## Ask One Thing

A question asks one thing at a time, because a question with two parts may retrieve passages for only one of them.

A question says what kind of answer it wants, such as a definition, a reason, a method or a comparison.

## Strip The Instructions

A question leaves out instructions to the system, such as "create a document about" or "can you tell me", and keeps only the topic.

In Reflector, an instruction phrase left in the query lowered a relevant document to fourth of five results.

In Reflector, a conversational web query returned mixed results while a short keyword query on the same topic returned eight correct results of eight.

## Use The Corpus's Own Terms

A question that uses a term from the glossary lets keyword search find every section containing that term.

A question about a person, method or tool uses the name the corpus uses for it.

## Questions The Corpus Cannot Answer

An off-corpus question asks about something the corpus does not cover, and the honest answer is that the corpus does not hold it.

A near-miss question asks for a detail the corpus does not contain about a topic it does cover, and the honest answer names the topic found and the detail missing.

In a Reflecting test on October 26, 2026, an off-corpus question about the capital of Australia and a near-miss question about a Lego hub's battery voltage passed no sentences through the relevance judge.

A rewrite of a question for retrieval, if the system offers one, is shown to the person for approval before it is used.

## Core Vocabulary

- **Retrieval** — In Reflecting, retrieval is finding the corpus sections that match a question, by meaning and by rare keywords.
- **Context words** — Context words are the words in a question that name its field, such as "in woodworking".
- **Coined term** — A coined term is a word or phrase invented within a project, which an embedding model may not recognize.
- **Compound question** — A compound question asks two or more things at once.
- **Off-corpus question** — An off-corpus question asks about something the corpus does not cover.
- **Near-miss question** — A near-miss question asks for a detail the corpus lacks about a topic the corpus does cover.
- **Question rewrite** — A question rewrite is a rewording of a question for retrieval, shown to the person for approval before use.

## Working Example

An illustrative case: a person asked at a hardware store for "something to stop the door slamming."

The clerk offered door stops, felt pads and a rubber wedge, none of which suited a door that swung shut by itself.

The person asked again, describing what the door did: "It closes on its own and bangs; is there something that slows it down?"

The clerk named the part: a door closer, and showed the adjustable kind.

The finding was that the field's own word, once known, found the right answer at once, where a description of the wish had not.

The lesson recorded was to describe what is actually happening, ask for the field's word for it, and keep that word in every question that follows.

## What This Standard Gives The Record

Asking good questions gives the record the exact wording of each question beside what retrieval returned for it.

A record of questions and results shows which wordings work, so that later questions can be asked better.
