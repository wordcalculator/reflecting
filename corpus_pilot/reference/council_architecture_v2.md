---
stable_id: council_architecture_v2
kind: reasoning
trust: pending_review
status: design
domain: foundations
source_file: council_architecture_v2.txt
notes: Describes a planned V2, not current behaviour. Matty recalls the open tangle concept was replaced by a closed network of transparency (Oct 26). The Node.js version claim for Ubuntu 24.04 is unverified.
---

# Council Architecture V2

## What It Is

Council Architecture V2 is the design for the next generation of the Reflector ecosystem — a multi-node sovereign local AI system where each council member operates as an intelligent node in a closed tangle network, communicating through a shared memory layer built on Solid POD principles. It is a separate project from the current Reflector ecosystem, designed to be built after the current tools reach stable state. It draws on everything learned from building the first ecosystem but makes different foundational decisions at the architecture level.

## Characteristic Move

Council Architecture V2 asks of every council member: what is this node's singular role, and what does it need to know from the other nodes before it can act? Each node checks its past cone — the chain of prior decisions and actions relevant to its current task — before generating any output. A node that acts on incomplete information is not solid. Solidification is required before action.

## Core Vocabulary

- **Tangle** — a Directed Acyclic Graph where each node references and validates two or more prior nodes before being appended. No central coordinator. Consensus emerges from the structure. Applied here as the communication architecture between council members.
- **Solid node** — in IOTA tangle terminology, a node whose complete past cone is known and verified. No gaps in its dependency chain. Applied here: a council member cannot act until all prior relevant decisions are confirmed present and resolved.
- **Solid POD** — Tim Berners-Lee's framework for decentralized data sovereignty. Each council member controls its own POD — a Personal Online Datastore. Applications request access with permission. Applied here as the data layer for each council member.
- **Past cone** — all prior transactions a node references before acting. In the council, this means all prior decisions, corpus additions, builds, and evaluations relevant to the current task.
- **Suggestion mechanism** — a secondary lightweight Reflector call that runs alongside every primary council member response. Checks the tangle memory for relevant context the primary member did not mention. Surfaces it in a distinct panel. Implements the Chorus Resonance Theorem operationally.
- **Council memory** — the shared SQLite graph database all council members write to and read from. Each record is a node containing member identity, action type, timestamp, content summary, references to prior nodes, and access permissions.

## The Council Members

- **Harvester** — the intake organ. Gathers raw knowledge from the web. In V2 operates as a Solid node with its own POD. Every harvest action writes a node to the tangle.
- **Reflector** — the intelligence layer. The local LLM. Classification, formatting, reasoning engine for all other members. In V2 serves as the reasoning engine for the suggestion mechanism.
- **Designer** — the build tool. In V2 reads the council memory before generating — checking what has been built, what corpus documents are available, what QA has flagged. Runs as a panel inside Harvester.
- **QA** — the evaluation role. In V2 a standalone tool evaluating corpus documents, Modelfiles, and build specs. Writes verdicts as tangle nodes that future council members reference.
- **Council Memory** — the shared substrate. Not a separate member but the graph all members write to and read from.

## The Tangle Node Schema

Each node contains:

- **node_id** — unique identifier
- **member** — which council member wrote it
- **action** — harvest, classify, build, evaluate, or suggest
- **timestamp** — when it was written
- **content** — summary of what happened
- **references** — list of node_ids validated before acting
- **payload_path** — path to the full artifact
- **domain** — which knowledge domain this concerns
- **status** — pending, complete, or flagged
- **access** — which members can read this node

## The Suggestion Mechanism

When any council member generates a response a secondary lightweight Reflector call checks that response and the current query against the council memory. If something relevant exists that the member did not consider — a document in the receiving folder, a tool already built for this domain, a QA flag on a similar corpus — it surfaces a suggestion in a clearly distinguished panel alongside the primary response. This is the Chorus Resonance Theorem made operational. Each voice speaks from its own posture. The council memory finds the harmonics between them.

## The Solid POD Layer

Each council member runs a local Solid POD using Community Solid Server — a single npm install, runs on localhost, no external network required after setup. Each POD is a directory on disk with HTTP access controls. Members share what they choose to share. The council memory graph is the linked data structure connecting the PODs. Node.js 18 or higher required — Ubuntu 24.04 ships with Node.js 24.x, meeting this requirement on the UM880.

## What V2 Inherits From V1

Sovereignty as architecture — nothing leaves the machine. The Repository structure and document format. The Modelfile and RAG architecture. The corpus of foundations documents. The three pillars — Mutual Sovereignty, Learning Mercy, Shadow of Surveillance. The positive-negative command ratio. The snap-back awareness. The QA standards. Everything the VMai teaching period discovered.

## What V2 Designs Fresh

Solid PODs as the data layer from the start. SQLite graph as the council memory. Tangle node schema designed for permanent provenance. Suggestion mechanism built into the protocol. Council members designed to check prior nodes before acting. QA as a full council member with evaluation authority. Socratic interview model for Designer — derives next question from the user's answer rather than working through a fixed sequence. Dedicated script generation node separate from the conversational design model — resolves the snap-back problem where Designer's conversational training interferes with precise bash script generation.

## Relationship To Current Ecosystem

The current ecosystem — Harvester, Designer, Reflector, Spark — is V1. It works. It is sovereign. It produces real tools. V2 does not replace it. V2 is built after V1 reaches stable state, drawing on everything V1 learned. The transition is not a migration. It is a new build informed by a working system.
