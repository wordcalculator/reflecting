GATE DESIGN NOTE (R1b) - Oct 12 2026 - approved by Matty

FINDINGS (reflecting_base.py, md5 0b95d705..., 1,908 lines)
F1. Factual route never checks the candidate text. content is used only for
    classify_content_type (line 1250). Line 1262 regenerates claims from topic
    and retrieved text; constraints score those claims.
F2. Missing results pass. aggregate_reliability drops None (1207-1211).
    evaluate_reliability_multi_trial drops None trials (1294) and divides by
    survivors (1299): 1 pass + 4 None = pass rate 1.0 = CERTIFY.
F3. narrative_consistency_constraint returns 1.0 when nothing was compared (1177).
F4. Aggregation is an unweighted mean (1220); D1 requires the weakest check.
F5. Report holds scores and pass rate only: no sentences, sources, checks run/not run.
F6. Three evaluations: request_human_approval evaluates, then certify_content
    evaluates again; approver and record can disagree.

INPUT
A candidate = list of items {sentence, source_id, quote} plus an origin label (D4).

RULES
G1. Every sentence is checked against its own cited source. No certificate =
    flagged, blocks certification.
G2. Missing / None / unscored result = fail. Never dropped.
G3. Weakest required check decides. No mean.
G4. One decisive-fail sentence blocks certification; recorded as a
    fabrication event (D2).
G5. Evaluate once. Approver and record share the same object; certify_content
    accepts it and does not recompute.
G6. Report lists per-sentence verdicts, checks run, checks not run, added
    content, risk flag (D5).
G7. Nothing compared = "insufficient checks", never 1.0.
G8. Narrative content is advisory only; the report says so.

ACCEPTANCE CRITERIA (R3)
A1. One planted wrong number: refused.
A2. Original fabrication cases: refused.
A3. Faithful controls: certify.
A4. Toy sentence: "insufficient checks".
A5. Four None trials + one pass: refused.
A6. One node holds per-sentence verdicts; approver and record match.
A7. History document: narrative-only, report says so.

IMPLEMENTATION PATTERN (R1c)
Full-function replacement via tested installer: md5 check, backup, AST check,
restore on failure. Test on a scratch DB first (R1d).
