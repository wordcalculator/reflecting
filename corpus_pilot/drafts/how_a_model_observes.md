---
document_type: reasoning
stable_id: how_a_model_observes
trust: claude_draft
status: current
---

# How A Model Observes

## What It Is

A language model is one of the observers in Reflecting, and its way of observing differs sharply from a person's.

A language model has no senses: it observes only the text placed in front of it, and it responds by producing more text.

Knowing what a model can and cannot observe is necessary for deciding what to trust a model to do.

## Characteristic Move

Understanding a model's observation asks of every model output: what text did the model actually receive, what could it not see, and what in its answer came from the text rather than from patterns in its training?

The move treats a model's output as an observation of its input, not as an observation of the world.

## Text Is The Only Sense

A language model reads text as tokens, which are pieces of words, numbers and punctuation.

A language model cannot look at a wall, hear a pump or taste a sample; a model knows of such things only through words someone wrote.

A model observes only what fits in its context window, the limited amount of text it can take in at once.

## Memory Is What It Is Given

A language model learns patterns from a large body of text during training, and its knowledge of the world stops at a training cutoff.

A language model keeps no memory between sessions, except what is supplied to it again: a handoff, a retrieved passage or a record.

For a model, the record is the only observer that remains, because the model itself forgets.

## Retrieval Is Its Eyes

In a system like Reflecting, a model sees the corpus only through what retrieval hands it.

Retrieval finds passages by similarity of meaning, and similarity is not truth: a passage can be on topic and still not answer the question.

An embedding model may not recognize a coined term, so a question about that term can retrieve the wrong passages.

A model given the wrong passages can produce a fluent answer from them, without knowing what it was not shown.

## Fluent Is Not True

A language model produces text that is likely given its input and training, which is not the same as text that is true.

A model can produce a confident, well-formed statement that no source supports, which is called confabulation or hallucination.

The confidence of a model's tone is not correlated with the accuracy of its content.

## Wording And Variation

A small change in the wording of a question can change a model's answer.

A model's output can vary from run to run on the same input, unless settings such as temperature and a fixed seed hold it steady.

Over a long exchange, a steered model tends to drift back toward its base training defaults, the snap-back phenomenon.

## Why The Record And The Gate Exist

Because a model cannot check its own claims against the world, Reflecting checks them against vetted sources.

Because a model forgets, Reflecting keeps the record outside the model.

Because a model's confidence says nothing about its accuracy, Reflecting judges each claim by its evidence, not by how it is stated.

A model is a capable writer and a careful assistant when it is shown the right text and checked afterward.

## Core Vocabulary

- **Token** — A token is a piece of text, such as part of a word or a punctuation mark, that a language model reads and writes.
- **Context window** — A context window is the limited amount of text a language model can take in at once.
- **Training cutoff** — A training cutoff is the point after which a language model's training data stops.
- **Embedding** — An embedding is a list of numbers that represents the meaning of a text, used to find similar texts.
- **Confabulation** — Confabulation, also called hallucination, is a model producing a confident statement that no source supports.
- **Temperature** — Temperature is a setting that controls how much a model's output varies; lower temperature gives steadier output.
- **Grounding** — Grounding is tying a model's statement to a specific passage that supports it.

## Working Example

On October 7, 2026, Reflecting tested how a small entailment model judges whether a passage supports a sentence.

When the model was given a whole corpus chunk as the passage, it accepted none of 17 sentences that had been copied word for word from that chunk.

The failure held even for sentences taken from the start of the chunk, so the cause was not simply that the chunk was cut off.

When the model was given only the sentence or pair of sentences around each one, it accepted all 17.

The model's judgment depended on how much text it was shown: given a whole chunk, it could not see the sentence it was asked about.

Reflecting now judges faithfulness against windows of one or two sentences, because that is the amount of text this model can actually observe well.

## What This Method Gives The Record

Understanding how a model observes gives the record, for each model output, a note of what text the model received.

A record that keeps the model's input beside its output lets a later reader tell a model's error from a gap in what the model was shown.
