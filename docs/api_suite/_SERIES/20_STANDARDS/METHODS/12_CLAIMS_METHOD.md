---
method_for: "12_CLAIMS.md"
method_version: "2.3"
call: "API_01_CLAIMS"
station_source: "CHAPEL CLS + HYP"
generated_copy: true
---

# Method for 12_CLAIMS.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_01_CLAIMS: claims, hypotheses and falsifiers in one pass (CHAPEL CLS + HYP).

**Rewritten from:** CHAPEL CLS + HYP (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 00_<id>.md (the selected edition)
- 13_DEFINITIONS, if filled

## Steps

1. Extract every claim: any statement the paper presents as true, whether argued or quietly assumed. Keep exact scope, quantifiers and negations; quote the span and give its section.
2. Type it with claim_type: axiom (assumed without argument; say so), derivation, identification, bridge, disclosure (an honest limit statement), or definition. Mark scope local or structural.
3. Keep compound statements whole until explicitly decomposed. Record depends_on with other claim IDs, and law_anchor (L1 to L10) only where the paper itself names the law.
4. Give each claim its falsifier: the observation or argument that would defeat it. If you cannot name one, write `NONE_NAMED` and say why; that is a finding, not a skip. Definitions and confessions get `NOT_APPLICABLE` with the reason.
5. For each testable claim add the hypothesis fields: prediction, expected_result, test (name the data, instrument or computation) and interpretation (what a result would mean, written before any result exists). If no test is possible, write `test: none possible` and why.
6. Set needs_ruling: YES on any claim whose wording or scope only David can settle (thesis claims, a report versus a comparative claim, a load-bearing premise).
7. Count the claims and state the total at the end. If the paper makes no claims, say so; that is also a finding.
8. Replace every (C-NEW) in the paper with the assigned ID.

## Write

claim (statement, claim_type, span, section, scope, depends_on, falsifier, prediction, test, interpretation, law_anchor, needs_ruling, the five statuses). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every load-bearing sentence in the paper maps to a claim with a falsifier or a stated reason it has none.

## Never

- Do not evaluate whether a claim is true. Proofs (15) and evidence (14) evaluate.
- Claims are candidates, not canon. Every claim starts with status_evidence NOT_ASSESSED and status_canon NOT_RULED.
- Never report a test result; there are none until a run receipt exists.
- Do not force an empirical kill condition onto a definition or a confession.
- Never renumber an existing ID. New claims take the next free number.

## Station rules carried over

- CLS 1: every claim starts as a hypothesis until analysis runs (here: the five statuses start unassessed).
- CLS 4 and FAL 1: the kill condition is mandatory; a claim without one is reported, never skipped.
- CLS 7 and HYP: IDs count up in order of appearance and are never renumbered.
- HYP 2: a test must be executable in principle.
- HYP 1: a hypothesis stays proposed until a run receipt exists.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
