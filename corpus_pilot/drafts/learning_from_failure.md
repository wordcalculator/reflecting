---
document_type: reasoning
stable_id: learning_from_failure
trust: claude_draft
status: current
---

# Learning From Failure

## What It Is

Learning from failure is the practice of examining what went wrong carefully enough that the same failure becomes less likely.

A failure is an observation: it shows where a system, a method or an assumption did not hold.

Fields such as aviation, medicine and software engineering have developed methods for studying failures without hiding them.

A failure that is recorded and studied becomes knowledge, while a failure that is hidden is likely to happen again.

## Characteristic Move

Learning from failure asks of every failure: what happened, what conditions allowed it, what defenses did not catch it, and what change would make it less likely?

The move looks at the system around the failure rather than stopping at the person nearest to it.

## Blameless Review

A postmortem is a written review of a failure, made after the failure is over.

A blameless postmortem focuses on what happened and why, rather than on who is at fault, so that people report honestly what they did and saw.

The engineer John Allspaw described blameless postmortems at the company Etsy in 2012, and the practice spread widely in software engineering.

A just culture, a term used by the safety researcher Sidney Dekker and others, separates honest error from reckless behavior, so that honest reports are not punished.

## Asking Why

The five whys is a method of asking why a failure happened, then why that cause happened, and so on, usually about five times.

The five whys comes from the Toyota Production System, associated with Sakichi Toyoda and Taiichi Ohno.

The five whys can stop too early at a convenient cause, and a single chain of whys can miss a failure that had several causes.

## Layers Of Defense

The psychologist James Reason described the Swiss cheese model of accidents in Human Error, published in 1990.

In the Swiss cheese model, each defense against failure is like a slice of cheese with holes, and an accident happens when the holes in several slices line up.

The Swiss cheese model explains why a serious failure usually needs several weaknesses at once, and why adding an independent layer of defense helps.

## Reporting Without Fear

In 1976 NASA began running the Aviation Safety Reporting System, which lets pilots and others report errors and near misses confidentially.

A near miss is a failure that almost happened, and studying near misses lets a system learn before anyone is hurt.

The pilot's checklist was adopted after a Boeing prototype bomber crashed in 1935 because a locking mechanism had not been released before takeoff.

## Keeping A Catalog Of Failures

A failure catalog is a list of failures that have actually happened, each with its cause, how it was found and what was changed.

A failure catalog lets a team recognize a failure it has seen before, and see whether a fix actually held.

A failure catalog includes failures in the process of checking itself, such as a check that was claimed to run but never did.

## Core Vocabulary

- **Postmortem** — A postmortem is a written review of a failure, made after it is over.
- **Blameless postmortem** — A blameless postmortem examines what happened and why, without assigning personal fault.
- **Root cause** — A root cause is a condition that, if changed, would have prevented a failure.
- **Five whys** — The five whys, from the Toyota Production System, is asking why a failure happened, repeatedly, to reach a deeper cause.
- **Swiss cheese model** — The Swiss cheese model, from James Reason, describes an accident as holes in several defenses lining up.
- **Near miss** — A near miss is a failure that almost happened.
- **Just culture** — A just culture separates honest error from reckless behavior, so that honest reports are not punished.
- **Failure catalog** — A failure catalog is a list of failures that actually happened, with their causes, discovery and fixes.

## Working Example

During Phase 3 of Reflecting, the function that generates claims one at a time had a docstring stating that a failed claim is retried once with a correction prompt.

A test of the retry path led to a direct reading of the code, and the code contained no retry logic at all: a failed claim was simply dropped.

An earlier note had described the retry logic as existing but untested, so the note itself was wrong as well as the docstring.

Asking why showed the cause: the docstring was written to describe the intended design, and nobody had checked it against the code.

The fix built the retry logic, corrected the note, and recorded both the missing code and the mistaken description.

The lesson recorded was that a description of code is not evidence of code, so a claim about what a function does is checked against the function itself.

## What This Method Gives The Record

Learning from failure gives the record each failure with what happened, why it was possible, how it was found and what was changed.

A record that keeps its failures, including failures of its own checking, lets a later reader trust its successes for good reason.
