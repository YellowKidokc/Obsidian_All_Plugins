---
method_for: "16_OBJECTIONS.md"
method_version: "2.3"
call: "API_05_ADVERSARY"
station_source: "CHAPEL FAL + objections (/EAST)"
generated_copy: true
---

# Method for 16_OBJECTIONS.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_05_ADVERSARY: try to kill the claims (CHAPEL FAL kill conditions as tests, plus the /EAST steelman). Runs after API_01. Kill tests go to 14.

**Rewritten from:** CHAPEL FAL + objections (/EAST) (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 00_<id>.md
- 12_CLAIMS
- 14_EVIDENCE_AND_TESTS

## Steps

1. For each major claim, build the strongest competing account with the same evidence and assumption budget.
2. State each objection in its strongest form, as its best advocate would (a named philosopher, physicist or theologian where one exists), then the paper's response or NONE_YET.
3. Use the paper's own rules against it first: an objection that turns the paper's stated test on itself is the most valuable kind.
4. Standing: OPEN, PARTLY_ANSWERED, ANSWERED or CONCEDED. Set needs_ruling: YES when the answer needs a premise only David can adopt.
5. Write each cheapest kill test as an E- record in 14 (protocol, kill signal, result NOT_RUN).
6. End with: what survived, what was exposed but not killed, and what is untestable and defended as such.
7. Include the hardest open problem for this paper, not only for its rivals.

## Write

objection (claim, objection, strongest_form, response, standing, needs_ruling). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every major claim has at least one serious objection on record and the survival summary is written.

## Never

- Do not count extra citations as victory.
- Do not mark ANSWERED unless the response actually meets the strongest form.
- Never strawman. If the objection would not make a serious physicist or theologian pause, find a better one.
- You are the door, not the executioner: record the test; David rules.

## Station rules carried over

- FAL 1: every claim gets a kill condition; none is a finding.
- FAL 2: untestable claims are named, defended, and cannot be promoted later.
- FAL 3: the kill signal must be specific enough to recognize.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
