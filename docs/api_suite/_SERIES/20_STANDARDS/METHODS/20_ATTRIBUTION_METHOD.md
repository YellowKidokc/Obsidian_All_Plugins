---
method_for: "20_ATTRIBUTION.md"
method_version: "2.3"
call: "EVERY AI CALL"
generated_copy: true
---

# Method for 20_ATTRIBUTION.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** EVERY AI CALL

## Read first

- what you just did

## Steps

1. Append one entry per contribution with `paper_kit.py attribute`, or by hand in the same block format.
2. Say in your own words what you contributed and what you think it is worth.
3. To disagree with an entry, add your own with responds_to.

## Write

attribution (date_utc, contributor, call, contribution_type, files, records, responds_to, self_assessment). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every call that changed a file has an entry.

## Never

- Never edit or delete another contributor's entry.
- Credit is not authority.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
