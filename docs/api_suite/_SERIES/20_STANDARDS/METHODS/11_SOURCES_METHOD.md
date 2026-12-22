---
method_for: "11_SOURCES.md"
method_version: "2.3"
call: "API_04_EVIDENCE"
station_source: "CHAPEL EVD (source side)"
generated_copy: true
---

# Method for 11_SOURCES.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_04_EVIDENCE: sources first, then the evidence records in 14 that use them (CHAPEL EVD).

**Rewritten from:** CHAPEL EVD (source side) (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 00_<id>.md
- 12_CLAIMS

## Steps

1. For every outside source the paper uses or should use, add an `S-` record with an exact locator.
2. Mark who brought it: cited_by_paper or supplied_by_ai.
3. Quote the exact passage when one matters; set quote_verified YES only if you actually checked it.
4. Record publication or retraction status only where actually checked.

## Write

source (title, locator, author, year, source_type, passage, quote_verified, provenance). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every citation in the paper has an S- record.

## Never

- Retrieval is not support: bearing and warrant go in 14_EVIDENCE_AND_TESTS.
- Do not invent database access, page numbers or quotes.

## Station rules carried over

- EVD 3: distinguish the paper's own cited evidence from evidence you supply.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
