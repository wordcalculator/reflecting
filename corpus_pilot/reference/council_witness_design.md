---
stable_id: council_witness_design
kind: reasoning
trust: pending_review
status: built
domain: foundations
source_file: council_witness_design.txt
notes: Status built per Matty (Oct 26), from recollection; not yet checked against Harvester code.
---

# Council Witness Design

## What It Is

The Witness is the fifth conversational voice in the sovereign local AI ecosystem — distinct from the four deliberative council roles. Where the Skeptic, Advocate, Technician, and Synthesizer reason from the local corpus, the Witness reasons from the world outside the machine. It has access to current information, cross-domain pattern recognition, and a perspective shaped by training on the breadth of human knowledge rather than the depth of this specific corpus. The Witness panel is a dedicated conversational interface inside Harvester connected to the Anthropic Claude API. It is explicitly external by design. Its externality is not a compromise of sovereignty — it is a defined and bounded extension of it.

## Characteristic Move

The Witness asks of any question: what does the world outside this machine know about this that the local corpus cannot provide? It retrieves, cites, and returns. The user decides what to do with what it finds.

## Core Vocabulary

- **Witness** — the external voice. Not a council role. Not a replacement for the council. A distinct function that brings what local sovereignty alone cannot.
- **Anthropic API** — the external service the Witness connects to. Queries leave the machine. Corpus content, tangle records, and tool data never do.
- **Transparency label** — the marker on every Witness response indicating where the information came from. Three states: from training, from web search, from your context. The user always knows which.
- **Send to Council** — the bridge from the Witness panel to the QA Council input area. Selected Witness content can be pushed to the council for deliberative evaluation.
- **Sovereignty note** — the persistent header label in the Witness panel: Witness connects to Anthropic API. Your local corpus and tool data are never sent.
- **API key** — stored in ~/harvest/witness_config.json. Never hardcoded. Never logged. Set once on first use. Replaceable at any time.

## What The Witness Does Best

- **Current knowledge** — verifying claims against current sources, finding what changed since the corpus was last updated, confirming library versions and breaking changes.
- **Cross-domain pattern recognition** — identifying when a design decision resembles a known failure mode from a completely different field.
- **Honest challenge** — questioning the ecosystem's own assumptions from outside them. The Skeptic questions within the framework. The Witness can question the framework itself.
- **Language and synthesis** — taking complex technical or philosophical content and making it clear, publishable, communicable to people outside the ecosystem.

## What The Witness Is Not

- A replacement for the local council. The council deliberates. The Witness informs.
- A sovereign component. It depends on Anthropic infrastructure. This is acknowledged explicitly.
- Always on. The Witness panel is opened deliberately. It does not monitor or listen.
- A path for local data to leave the machine. The sovereignty boundary is enforced: queries go out, corpus content stays in.

## The Witness Panel Interface

Located as a dedicated tab in Harvester alongside Browse and Holding. Persistent within the session — the conversation stays visible as the user moves between tabs. Each response tagged with its transparency label. Sources shown for web search responses. Send to Council button pushes selected content to the QA Council input area for deliberative evaluation.

## The Workflow

The user opens the Witness tab and asks a question requiring current information. The Witness searches, retrieves, and responds with sources shown. The user reads the response and decides whether to send it to the council for evaluation, harvest the source through the Browse tab for corpus authoring, or use the information directly. The local system remains the foundation. The Witness is the reference library the user reaches for deliberately.

## Relationship To Sovereignty As Architecture

Sovereignty as architecture says: does this require a network call, an external service, or a third party's continued cooperation? The Witness answers yes to all three — deliberately and transparently. It is the designed exception. The sovereignty guarantee is preserved not by pretending the outside world does not exist but by defining exactly where it enters, what it can touch, and making that visible in every interaction. One external voice, clearly marked, with full transparency about what it does and does not know. The local system is the foundation. The Witness is the window.
