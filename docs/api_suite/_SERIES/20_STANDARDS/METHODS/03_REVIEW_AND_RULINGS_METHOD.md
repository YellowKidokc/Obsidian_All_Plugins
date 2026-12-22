---
method_for: "03_REVIEW_AND_RULINGS.md"
method_version: "2.3"
call: "API_10_REVIEW + David (rulings)"
station_source: "CHAPEL WIT + CAN"
generated_copy: true
---

# Method for 03_REVIEW_AND_RULINGS.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_10_REVIEW runs last. It weighs the record per claim (CHAPEL WIT) and prepares the canon ballot and carryover list (CAN). David alone writes rulings.

**Rewritten from:** CHAPEL WIT + CAN (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 00_<id>.md
- 12 to 18 (all records)
- _API_CALLS (which calls ran, which did not)
- 20_ATTRIBUTION

## Steps

1. List inputs_reviewed: which calls' records you were given. A call that did not run weighs as unknown, not as zero; say which are missing.
2. One `R-` review per claim that matters: verdict held, broke, overstated or open, recommendation proceed, revise, hold or retire, and a rationale of 100 words or fewer grounded only in the records.
3. Carryover into the real manuscript: one `R-` review per proposed change, scope `carryover`, with disposition MUST_CARRY, SHOULD_CARRY, MAY_CARRY or DO_NOT_CARRY, target_section, current_text, proposed_change, reason, source records and blast_radius.
4. Adversarial ballot: the strongest case for candidacy and the strongest case against, each with the actor or model that wrote it. If one actor wrote both, disclose it as an independence limit.
5. Yield diagnosis: substantive findings, carry counts, claims unchanged after real review, questions the calls failed to expose. If a substantial paper yields only trivial edits, say SHALLOW_RUN and suggest better focus questions instead of inventing changes.
6. Recommendation for the whole paper: PROPOSE_CANDIDATE, KEEP_REVIEW, PROPOSE_RETIREMENT, HOLD, NO_MATERIAL_CHANGE or SHALLOW_RUN.
7. Anything only David can decide: set needs_ruling: YES on the record it concerns.

## Write

review (reviewer, scope, verdict, recommendation, inputs_reviewed, rationale, disposition); ruling (subject, decision, date) is David's only. Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every major claim has one review, the carryover list is written, and both sides of the ballot are on record.

## Never

- Never write `kind: ruling`. David alone rules canon.
- No new material: no new claims, evidence or arguments of your own.
- Never average claims or mixed outcomes into one score.
- NOT_RUN, FAILED, NOT_APPLICABLE and NO_MATCH are different; keep them apart.
- Do not rewrite the manuscript; propose carryover.
- Preserve dissent, refutations and negative results.

## Station rules carried over

- WIT 2: missing stations weigh as unknown.
- WIT 3: an honest open beats a confident guess.
- WIT 4 and CAN 1: you recommend; David rules.
- CAN 5: a formal receipt supports only its exact theorem.
- CAN 6: similarity is not isomorphism; WIT is a type.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
