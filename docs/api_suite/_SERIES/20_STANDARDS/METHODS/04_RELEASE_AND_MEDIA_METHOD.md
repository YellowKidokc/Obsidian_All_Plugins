---
method_for: "04_RELEASE_AND_MEDIA.md"
method_version: "2.3"
call: "API_10_REVIEW (recommendation) + David (authorization)"
station_source: "CAN (publication side)"
generated_copy: true
---

# Method for 04_RELEASE_AND_MEDIA.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_10_REVIEW: publication gaps and a recommendation only. David authorizes release.

**Rewritten from:** CAN (publication side) (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 03_REVIEW_AND_RULINGS
- 19_FAQ_AND_SPOKEN
- .BACKSIDE/20_MEDIA

## Steps

1. List publication gaps: unresolved needs_ruling items, MUST_CARRY changes not yet in the manuscript, missing PLAIN or FORMAL registers, OPEN objections against load-bearing claims.
2. Give a recommendation only.
3. Index each media master with an `M-` record pointing at its Backside path.

## Write

media (title, path, used_in). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every media file used by the paper is indexed and the gap list is current.

## Never

- Never set release state to anything but NOT_AUTHORIZED; only David authorizes.
- Never copy binaries into the paper folder.

## Station rules carried over

- CAN 9: the generated artifact never contains a David ruling.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
