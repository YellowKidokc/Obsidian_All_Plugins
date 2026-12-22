---
method_for: "21_ENGINE.md"
method_version: "2.3"
call: "paper_kit.py (no model)"
station_source: "moved_to_python: CHECK_LINKS, CHECK_FRESHNESS"
generated_copy: true
---

# Method for 21_ENGINE.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** No model call. `paper_kit.py api-record` writes RUN- pointers here; `paper_kit.py check` replaces the old link and freshness stations (CHECK_LINKS, CHECK_FRESHNESS).

**Rewritten from:** moved_to_python: CHECK_LINKS, CHECK_FRESHNESS (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- all files
- .BACKSIDE/01_JSON/<id>/
- .BACKSIDE/10_RUNS/<id>/
- _API_CALLS

## Steps

1. Let `api-record` add a `RUN-` pointer for each API run (call, model, date_utc, receipt, input_sha256). Add one by hand only for a run made outside the kit.
2. Run `paper_kit.py check`: it reports duplicate IDs, missing link targets, missing API slots and unmerged results.
3. Compare pinned input hashes to the current paper; mark affected receipts stale in a note without overwriting their historical outcome.

## Write

run (call, model, date_utc, receipt, input_sha256). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every run has a pointer and `paper_kit.py check` passes.

## Never

- Never rename, move or delete automatically.
- Unchanged input means no new model run.

## Station rules carried over

- Audit R11: one ID scheme. The station `<DOCID>::...` and `<DOCID>/CLS-NNN` IDs are not used in packets.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
