---
method_for: "02_DRAFT_LOG.md"
method_version: "2.3"
call: "David + drafting AI"
generated_copy: true
---

# Method for 02_DRAFT_LOG.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** David + drafting AI

## Read first

- 00_<id>.md

## Steps

1. When a draft is a real milestone, save it beside the paper as `DRAFT_nn_<id>.md`.
2. Add a `D-` record: edition, date, file, what changed and why.
3. If David freezes it, add its SHA-256; never reuse a label or hash.

## Write

draft (edition, date, file, sha256, note). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every DRAFT file has a D- record.

## Never

- Do not log every save; Git does that.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
