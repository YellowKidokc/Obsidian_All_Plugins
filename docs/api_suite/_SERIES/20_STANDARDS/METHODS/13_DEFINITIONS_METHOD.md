---
method_for: "13_DEFINITIONS.md"
method_version: "2.3"
call: "API_02_DEFINITIONS"
station_source: "DEF registry prompt + HSL/COL DEFS tables"
generated_copy: true
---

# Method for 13_DEFINITIONS.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_02_DEFINITIONS: one definition per term, with a verbatim quote (DEF registry rules, per paper; HSL DEFS rows feed it).

**Rewritten from:** DEF registry prompt + HSL/COL DEFS tables (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 00_<id>.md
- 12_CLAIMS
- the series definitions registry, if one exists, and other papers' 13_DEFINITIONS for the same terms

## Steps

1. List every technical term, primitive, symbol and assumption the claims use.
2. Give one definition per term in one sentence. Prefer the paper's own definition and mark it `DRAFT - from paper`; otherwise `DRAFT`.
3. Every definition keeps a verbatim quote of 25 words or fewer from the paper, with its section. No quote, no record.
4. Separate the senses of truth, coherence, information, grace and root where the paper uses more than one; give each sense its own record.
5. A term the paper uses without defining gets definition `none supplied`, standing GAP. Never invent one.
6. If another paper or the registry defines the same term differently, record both with their quotes in conflicts_with and set needs_ruling: YES. Do not pick a winner.
7. Greek and Hebrew meanings need a cited lexical source and the sense in context.
8. List every extra premise a claim needs that the paper never states (as a definition record with term `premise: ...`, standing UNSTATED_PREMISE).

## Write

definition (term, definition, quote, section, level, standing, used_by, conflicts_with, needs_ruling). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every technical term in the claims has one definition, a GAP record, or a CONFLICT awaiting David.

## Never

- Do not let etymology prove doctrine.
- Conflicts are rulings, not merges.
- A wrong definition spreads everywhere: when in doubt mark DRAFT and say why.

## Station rules carried over

- DEF 1: one definition per term.
- DEF 2: never invent a definition; mark `none supplied`.
- DEF 3: conflicts go to David.
- DEF 4: every row keeps a verbatim quote of 25 words or fewer.
- HSL DEFS: words above 9th-grade level in the PLAIN paper get a simple definition row here too.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
