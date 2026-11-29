---
document_type: reasoning
stable_id: calibration_and_uncertainty
trust: claude_draft
status: current
---

# Calibration And Uncertainty

## What It Is

Calibration is the match between how confident an observer is and how often the observer turns out to be right.

A well-calibrated observer who states seventy percent confidence across many claims is right about seventy percent of the time.

An overconfident observer is right less often than their confidence says, and an underconfident observer is right more often.

Calibration can only be measured from a record, because it compares many stated confidences with many outcomes.

A language model's confidence of tone is not a calibrated confidence, so Reflecting never reads a model's certainty as evidence.

## Characteristic Move

Calibration asks of every judgment: how confident should this judgment be, given how often judgments like it have been right before?

When the record shows a kind of judgment missing often, the stated confidence for that kind of judgment is lowered.

## Reasoning Under Uncertainty

A base rate is how common something is before any particular evidence is considered.

Base-rate neglect is the error of judging a case by its vivid details while ignoring how common such cases are.

Updating is changing a confidence by the right amount when new evidence arrives, neither ignoring the evidence nor overreacting to it.

Bayes' theorem, from the work of Thomas Bayes published in 1763, describes how a probability should be updated in light of new evidence.

Saying "I do not know" is a calibrated answer when the evidence does not support any confident answer.

## Stating Uncertainty Plainly

A qualifier such as "probably" or "in most cases" tells the reader how strongly a claim is held.

In 1964 Sherman Kent of the CIA proposed tying estimative words such as "probable" and "almost certain" to ranges of probability, because readers understood the bare words very differently.

A stated range, such as "between 40 and 60 percent", is more checkable than a single precise number held with false confidence.

In Reflecting, an unscored check or an insufficient check is reported as such, rather than rounded into a pass or a fail.

## Measuring Calibration

The Brier score, proposed by Glenn Brier in 1950, measures the accuracy of probability forecasts; lower scores are better.

The political scientist Philip Tetlock's studies of forecasting found that keeping score, and updating in small steps, improves judgment.

## Core Vocabulary

- **Calibration** — Calibration is the match between an observer's stated confidence and how often the observer is right.
- **Overconfidence** — Overconfidence is being right less often than one's stated confidence implies.
- **Base rate** — A base rate is how common something is before particular evidence is considered.
- **Base-rate neglect** — Base-rate neglect is judging a case by its details while ignoring how common such cases are.
- **Updating** — Updating is changing a confidence by the right amount when new evidence arrives.
- **Qualifier** — A qualifier is a word or phrase stating how strongly a claim is held.
- **Brier score** — The Brier score is a measure of the accuracy of probability forecasts, where lower is better.

## Working Example

On October 26, 2026, Claude predicted the line count of each new file before Matty checked it, and each prediction was scored.

Claude predicted about 40 lines for the first handoff addendum, and the file had 27.

Claude predicted 64 lines for a new script, and the file had 69.

Claude predicted 38 lines for a second handoff addendum, and the file had 35.

The record showed that this kind of judgment missed repeatedly, so Claude began labelling line-count predictions as unreliable and relying on a check instead.

A later prediction of 2657 lines for the edited base file hit exactly, because that prediction was computed rather than estimated.

The record turned a confident habit into a calibrated one: estimate less, compute more, and say so.

## What This Method Gives The Record

Calibration gives the record a confidence for each inference, stated in plain words or ranges.

A record that pairs confidences with outcomes lets the observer learn which kinds of judgment deserve trust and which do not.
