---
method_for: "05_TANGENTS.md"
method_version: "2.3"
call: "ANY (David or AI)"
generated_copy: true
---

# Method for 05_TANGENTS.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** ANY (David or AI)

## Read first

- 00_<id>.md
- 10_AI_NOTEPAD

## Steps

1. Add a `TG-` record for any idea that is related but not part of this paper's argument.
2. When one earns its place, set status to PROMOTED_TO_CLAIM / PROMOTED_TO_BRIDGE / NEW_PAPER and fill promoted_to.

## Write

tangent (title, status, promoted_to). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

no live thread exists only in a chat.

## Never

- Do not delete a dropped tangent; set status DROPPED.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
