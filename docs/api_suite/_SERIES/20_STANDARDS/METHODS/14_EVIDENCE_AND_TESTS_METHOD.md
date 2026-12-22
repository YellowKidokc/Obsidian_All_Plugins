---
method_for: "14_EVIDENCE_AND_TESTS.md"
method_version: "2.3"
call: "API_04_EVIDENCE (+ API_05_ADVERSARY tests, API_14_CONSILIENCE when gated in)"
station_source: "CHAPEL EVD + FAL + CNS"
generated_copy: true
---

# Method for 14_EVIDENCE_AND_TESTS.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_04_EVIDENCE writes evidence with a written warrant (CHAPEL EVD). API_05_ADVERSARY adds kill tests here. API_14_CONSILIENCE runs only when a claim cites three or more witnesses.

**Rewritten from:** CHAPEL EVD + FAL + CNS (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 12_CLAIMS
- 11_SOURCES
- 16_OBJECTIONS (for kill tests)

## Steps

1. Tie every evidential assertion to an exact source span or data item, with bears = supports, undermines, mixed or neutral.
2. Write the warrant: why this evidence bears on this claim, as an inference. If you cannot write it, the item is not evidence; record that as a finding.
3. Label provenance: cited_by_paper or supplied_by_ai. Record source independence.
4. Strength: strong, moderate, weak or anecdote. Anecdote is allowed; hiding it is not.
5. Kill tests (from API_05): kill_condition, inputs, controls and the expected kill signal; status tested, untested or untestable; result NOT_RUN until a run exists.
6. For runnable tests give seeds, tolerances, units and the replay procedure. Raw output goes to .BACKSIDE/10_RUNS/<id>/; the record points at it.
7. API_14 (gated): freeze the exact target claim, build the ancestry graph, collapse dependent families, run all four controls (common cause, selection, rival target, contradiction search), name any novel constraint, and give one result: ROBUST_CONSILIENCE, PARTIAL_CONSILIENCE, APPARENT_CONVERGENCE, DEPENDENCE_COLLAPSE, CONTRADICTION, INSUFFICIENT_INDEPENDENCE_DATA or NO_CONVERGENCE.

## Write

evidence (claim, source, evidence_type, bears, warrant, provenance, strength, protocol, result, receipt). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every claim with a falsifier has at least one evidence or test record, even if NOT_RUN.

## Never

- Never round mixed toward comfortable; undermining evidence counts as much as supporting.
- A hash proves preservation, not truth.
- Scripture can evidence what a passage says, not an empirical physics claim.
- Evidence is not proof.
- Never count models, summaries, files or disciplines as independent because their labels differ; formal consequences of the same premises are not independent witnesses.
- No truth percentages.

## Station rules carried over

- EVD 1: no warrant, no evidence.
- EVD 3: label the paper's evidence apart from evidence you supply.
- FAL 2: untestable must be named and defended, and an untestable claim cannot later be promoted.
- FAL 3: vague falsifiers do not count.
- CNS: refuse with INSUFFICIENT_INPUT when fewer than three witnesses or no exact target.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
