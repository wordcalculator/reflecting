---
document_type: standard
stable_id: vetting_and_review
trust: claude_draft
status: current
---

# Vetting And Review

## What It Is

Vetting and review is the person's part of making the Reflecting corpus: deciding which sources can be trusted, reading the approval card, and responding when the gate refuses a sentence.

The gate checks whether a sentence is faithful to its quote, and only a person can decide whether the source behind the quote deserves trust.

Vetting and review also covers testing the baseline corpus, which was drafted without review, through the interface.

## Characteristic Move

Vetting and review asks of every source: is this source in a position to know, and do I accept it as a source?

Vetting and review asks of every approval card: which checks ran, which passed, and why was the sentence certifiable or not?

## Vetting A Source

A person vets a source by reading it whole before anything is certified against it.

A vetted source has a known origin: who wrote it, when, and from what knowledge.

A vetted source has a stated status: whether it describes what exists now, a plan, or an idea.

A person vetting a source checks any claim in it that can be checked directly, such as a file path, a date or a number.

A person vetting a source notes any conflict with another source rather than silently choosing one.

## Choosing A Trust Label

The trust label author is chosen when the source is the person's own work and they stand behind it as written.

The trust label reviewed is chosen when the person has read the source and accepts it, even if they did not write every word.

The trust label unreviewed is chosen when the source is not ready to be used.

Only a source labelled author or reviewed can be used to certify a sentence.

## Reading The Approval Card

The approval card shows the sentence, the quote that is meant to support it, and the source section the quote came from, with that source's trust label.

The approval card lists each check that ran and whether it passed.

The approval card shows the gate's verdict: pass, fail, or unscored.

The approval card shows whether the source's trust is cleared, and whether the sentence is certifiable.

The approval card shows relevance as information only; relevance never makes a sentence certifiable or refused.

## What Each Check Means

The check quote_in_material confirms that the quote appears in the retrieved source material.

The check quote_entails_sentence asks the first judge whether the quote supports the sentence.

The check second_judge_entails asks an independent second judge the same question for a paraphrased sentence.

The check number_containment confirms that every number in the sentence appears in the quote.

The check negation_parity confirms that the sentence and the quote contain the same number of negation words.

A decisive failure, such as a contradiction or a number missing from the quote, marks the sentence as a possible fabrication.

## Responding To A Refusal

A refusal is final, and the remedy is to change the sentence or its support, never to argue with the verdict.

A refused sentence can be rewritten to say only what the quote says.

A refused sentence can be given a better source, if one exists and has been vetted.

A refused sentence can be replaced by the quote itself, word for word, which is quote mode.

A refused sentence that states the person's own view can be recorded as attested, never as certified.

## Reviewing A Draft Through The Interface

A baseline document labelled claude_draft is reviewed by asking it real questions through the interface and reading what it returns.

A reviewer looks for statements that are wrong, out of date, biased, or presented with more certainty than the evidence allows.

A reviewer records each problem found, and the document is corrected by supersession.

A document that passes review is relabelled, so that it can later serve as a source.

## Core Vocabulary

- **Vetting** — Vetting is a person's review of a source before anything is certified against it.
- **Approval card** — The approval card is what a person reads before deciding on a sentence: the sentence, quote, source, checks, verdict, trust and relevance.
- **Certifiable** — A sentence is certifiable when it passes every gate check and its source's trust is cleared.
- **Decisive failure** — A decisive failure is a gate failure that marks a sentence as a possible fabrication, such as a contradiction or a number missing from the quote.
- **Plain failure** — A plain failure is a gate failure that refuses a sentence without marking it as a fabrication, such as a negation mismatch.
- **Unscored** — An unscored item is one whose check could not run, and an unscored item is never treated as a pass.
- **Trust cleared** — Trust is cleared when a quote's source is labelled author or reviewed.
- **Quote mode** — Quote mode is replacing a refused paraphrase with the source sentence word for word.

## Working Example

On October 26, 2026, the corpus maker's self-test produced approval cards for sentences about the Witness.

One card showed the sentence "The Witness stores all corpus content on Anthropic servers" with the quote "The Witness searches, retrieves, and responds with sources shown."

That card showed both judges failing, with the decisive reasons quote_contradicts_sentence and second_judge_contradicts, a relevance of 0.699, and certifiable no.

The reviewer's reading is that the high relevance meant only that the sentence was on topic, and the gate correctly refused a fabrication.

Another card showed the faithful sentence "The Witness is the fifth conversational voice in the sovereign local AI ecosystem" passing all five checks.

That card still showed certifiable no, because the source was labelled pending_review and its trust was not cleared.

The reviewer's response to the second card is not to rewrite the sentence but to vet the source.

## What This Standard Gives The Record

Vetting and review gives the record each source's trust label with the person's reason for it, and each refusal with the remedy chosen.

A record of vetting decisions lets a later reader see not only what was certified but why its sources were trusted.
