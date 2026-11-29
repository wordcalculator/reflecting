# Glossary Vetting Record

Vetted by Matty, term by term, with Claude giving the reasoning for each definition. Started October 28, 2026. Answers: keep, correct (with the new text), remove, or not sure. The glossary file is changed only after every section is done.

## Section 1: Reliability And The Gate (17 terms, done Oct 28)

1. Certification gate: keep
2. Certified: keep
3. Attested: keep
4. Refusal: correct. A refusal is the gate's decision not to certify a sentence; in Reflecting a refusal is final and is never reversed by prompting or override, and the remedy is to rewrite the sentence, quote the source, add a source, or attest.
5. Charter: correct. The Reflecting charter weighs a false acceptance as fifty times more costly than a false refusal, sets no target for how many paraphrases must pass, and lets quote mode cover what paraphrase cannot.
6. Faithfulness: keep
7. Quote mode: keep
8. Number containment: correct. Number containment is the gate check that every number written in digits in a sentence also appears in its quote; numbers written as words are not yet checked.
9. Negation parity: keep
10. Second judge: correct. The second judge is a second, separately trained entailment model that must also accept a paraphrased sentence before the sentence is certified; a verbatim sentence does not need it.
11. Unscored: keep
12. Fabrication event: correct. A fabrication event is a decisive failure at the gate: a number missing from the quote, a quote missing from the material, a defined term missing from the quote, or a contradiction found by either judge.
13. Approval card: keep
14. Author mode: keep
15. Draft mode: correct. Draft mode is the corpus maker's mode in which a model proposes sentences and a person approves or rejects them.
16. Trust label: correct. A trust label records how far a source is trusted: author, reviewed, unreviewed, pending_review, or claude_draft; only sources labelled author or reviewed can be certified against.
17. Vetting: keep
## Section 2: The Record (8 terms, started Oct 28)

18. The record: keep (the gate's check on "record" stays, though it is an everyday word)
19. Tangle: keep
20. Append-only: keep (open item: check reflecting_tangle.py for edits to old rows)
21. Hash verification: keep (open item: check which fields the hash covers)
22. Supersession: keep
23. Stable id: keep
24. Provenance: keep
25. Past cone: keep

## Section 3: Steering A Model (12 terms, done Oct 29)

26. Positive directive: keep
27. Negative restriction: keep
28. Attractor: keep
29. Repulsor: keep
30. Static loop: keep
31. Positive-negative command ratio: keep
32. Snap-back phenomenon: keep
33. Base training defaults: keep
34. Steered posture: keep
35. Drift: correct. In Reflecting, drift most often means the gradual movement of a language model's behavior away from its steered posture toward its base defaults; the same word describes a person's reasoning or an instrument slowly moving away from where it was set.
36. Posture reminder: keep
37. Lexicon layer: keep
## Section 4: Foundations And Pillars (17 terms, done Oct 29)

38. Repeatable truth: keep
39. Re-entry: keep
40. Reflective stability: keep
41. Cross-context coherence: keep
42. Resistance to collapse: keep
43. Provisional stability: keep
44. Mutual sovereignty: keep, later meaning only (the VMai sense "a learner, not a tool" is not added)
45. Learning mercy: correct. Learning mercy is the principle that a system for learning is forgiving of failure by its architecture, treating an error as information rather than failure; the mercy is toward the person, while the strictness stays with the claim.
46. Shadow of surveillance: keep, later meaning only (the VMai sense of persistence and impermanence is not added)
47. Sovereignty as architecture: keep
48. Designed exception: keep
49. Dual memory: keep
50. Corpus: correct. The corpus is the teaching memory: documents that teach how to approach a problem, searched by meaning and by keyword.
51. Data layer: correct, restoring Matty's original list. The data layer is the programming memory: structured records of specific facts, measured values, known relationships and documented cases, searched by exact lookup.
52. Unified Cognitive Postulation: correct, using the charter's own words. The Unified Cognitive Postulation, C = (M x E x R)^T, describes cognition as the product of memory, experience and relevance, raised to time understood not as passive duration but as iterative exposure cycles.
53. Chorus Resonance Theorem: keep (Claude's summary; replace with the charter's wording if it is found)
54. C0: keep
## Section 5: Council And Dialogue (9 terms, done Oct 29)

55. QA Council: keep, as four roles (the Archivist is not added)
56. Skeptic: keep
57. Advocate: keep
58. Technician: keep
59. Synthesizer: correct. In the QA Council, the Synthesizer speaks last and states what emerges from the other voices' productive tension that none of them could reach alone, as a finding rather than a compromise.
60. Witness: keep, and revisit when the newer Harvester or the council files are vetted. Matty's recollection: the Witness looks at what was done, the process rather than the answer.
61. Universal Council: keep, and revisit together with the Witness
62. Positionality: correct. In the council, positionality is the orientation a voice brings to a problem, set by its opening seed and maintained through the exchange; more broadly, it is how an observer's own position shapes what they notice and how they interpret it.
63. Harmonic resonance: keep
## Section 6: Observation (3 terms, done Oct 29)

64. Observation: keep
65. Inference: keep
66. Observation cycle: keep

## Section 7: Names In The Ecosystem (7 terms, done Oct 29)

67. Reflector: correct. Reflector is the first local AI system of the ecosystem, the knowledge accumulator built after the VMai period; the name also stands for the whole family of tools, the Reflector Sovereign AI Ecosystem.
68. Reflecting: keep (watch: a model-added "In Reflecting" will be refused by the key-term check)
69. Harvester: keep
70. Designer: keep
71. QAllm: keep
72. VMai: keep as is
73. Primary: keep (watch: an everyday word now checked by the gate; the first candidate if it causes refusals)

## Summary

73 terms vetted by Matty on October 28 and 29, 2026: 58 kept, 15 corrected. To revisit: Witness and Universal Council (when the newer Harvester or the council files are vetted), Chorus Resonance Theorem (if the charter's wording is found), Primary (if it causes false refusals).
