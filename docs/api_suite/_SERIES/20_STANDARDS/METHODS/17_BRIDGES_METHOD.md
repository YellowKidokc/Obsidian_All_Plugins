---
method_for: "17_BRIDGES.md"
method_version: "2.3"
call: "API_07_BRIDGES + API_08_AXIOMS (+ API_13_MEQ when gated in)"
station_source: "BRG v2 + AXA v2 + CHAPEL LNK + MEQ v2"
generated_copy: true
---

# Method for 17_BRIDGES.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_07_BRIDGES grades carries across domains and needs the ORB- receipt from API_06 (BRG v2). API_08_AXIOMS aligns the paper with the pinned Axiom Atlas (AXA v2 + CHAPEL LNK). API_13_MEQ runs only when the paper mentions the Master Equation or chi.

**Rewritten from:** BRG v2 + AXA v2 + CHAPEL LNK + MEQ v2 (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 12_CLAIMS
- 18_OPERATORS_AND_ORBITS (the ORB- record and its native_boundary_for_BRG)
- the target paper's 12_CLAIMS
- API_08: the pinned AXIOM_ATLAS with version and sha256
- API_13: the pinned Master Equation reference with sha256

## Steps

1. API_07: if there is no ORB- record for this paper version, stop and write ORB_RECEIPT_REQUIRED in 10_AI_NOTEPAD. Do not rebuild the boundary yourself.
2. Name source_domain and target_domain. If the paper only illustrates and never transfers, write no B- record; note `bridge_present: NO`.
3. Copy native_boundary_for_BRG verbatim. A bridge that needs the boundary moved is OUT_OF_BOUNDARY and fails.
4. For each real connection add a `B-` record: source claim here, target as a qualified ID (MIM.04.INVARIANCE:C-003, LAW:L5, DOMAIN:..., AXIOM:...). Say which ORBITS roles carry (preserved) and which fail (lost, with the relation that breaks).
5. Name the strongest rival or negative control (shared vocabulary, shared author, shared metaphor, selection) and what would rule it out.
6. Grade ISO, PART, CON or ANLG and give grade_ceiling_reason. Use UNGRADED only when the grade is pending. bridge_type is ISO_M, ISO_G, ISO_E, ISO_L, ISO_N, ISO_P or WIT.
7. Quote any loose use of analogy, correspondence or isomorphism in the paper and say which grade it actually earns.
8. API_08: state axiom_version. For each matched axiom write a B- record with bridge_type AXIOM, target AXIOM:<id> copied exactly, relation supports, requires, extends or contradicts, locators on both sides, and derivation_direction PAPER->AXIOM, AXIOM->PAPER or INDEPENDENT_CONVERGENCE. List floating claims (load-bearing, no axiom) and exceeds_premises in 10_AI_NOTEPAD and flag them on the claim.
9. API_13 (gated): state the pinned form chi(X) = C_W[prod of 9 X_i]. Map paper objects to coordinates with mapping_kind; name added assumptions; search for a counterexample; grade the mapping. If the paper does not use the equation, write NO_MATCH in the notepad and stop.
10. Put a wikilink to the target paper in the notes so Obsidian draws the edge, then run `paper_kit.py index` and fix any target that does not resolve.

## Write

bridge (bridge_type, grade, source, target, direction, relation, law_anchor, preserved, lost, rival, grade_ceiling_reason, falsifier, derivation_direction). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every cross-paper dependency in 12_CLAIMS has a bridge, every axiom the paper leans on is aligned, and floating claims are listed.

## Never

- WIT is a type, never a grade.
- No ISO where a single exhibited ORBITS role fails to carry; ISO needs an inverse map and predictions in both domains.
- Never promote the paper's own word 'isomorphism' to a grade without the inverse shown.
- Never invent an axiom ID; an ID not in the pinned Atlas is UNKNOWN_AXIOM_ID and is reported, not used.
- A Scripture citation is a witness, not an axiom match, unless the Atlas lists the passage. Supports is not proves.
- Never write the retired ten-factor or integral form of the Master Equation; report RETIRED_FORM_ENCOUNTERED if the paper uses it.
- Never fill equation coordinates by analogy.

## Station rules carried over

- BRG: refuse without the ORB receipt; never move the boundary.
- AXA: do not reverse the direction of dependence.
- AXA: contradicts is a high-value finding; never soften it into tension.
- LNK: contradicts between claims in the same paper is a finding; a claim with no links is an island, report it.
- MEQ: NO_MATCH is a complete, successful result; the receipt never shows that the Master Equation is correct.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
