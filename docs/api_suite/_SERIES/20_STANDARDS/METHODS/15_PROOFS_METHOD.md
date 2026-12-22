---
method_for: "15_PROOFS.md"
method_version: "2.3"
call: "API_03_PROOFS, then API_09_FORMAL_SCOPE"
station_source: "CHAPEL PRF + L4O + CHAPEL APY/AZ3/AL4"
generated_copy: true
---

# Method for 15_PROOFS.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_03_PROOFS grades each derivation as the paper gives it (CHAPEL PRF). API_09_FORMAL_SCOPE then scopes at most five formal jobs in Lean, Z3 or Python (L4O, absorbing CHAPEL APY, AZ3 and AL4). Both write P- records here.

**Rewritten from:** CHAPEL PRF + L4O + CHAPEL APY/AZ3/AL4 (`.APICALLS` station prompts, read 2026-12-04). The station rules that still hold are kept below; their old IDs (`<DOCID>/CLS-001` and the like) are replaced by this kit's record IDs.

## Read first

- 12_CLAIMS
- 13_DEFINITIONS
- existing receipts in .BACKSIDE/60_RECEIPTS and .BACKSIDE/10_RUNS/<id>/ (for API_09)

## Steps

1. API_03: for each claim the paper argues for, lay out the derivation the paper actually gives, as numbered steps, not the one it should have given.
2. List assumptions_used, including declared roots. Declared roots (for example God Is, where the paper declares it) are premises, not gaps; every additional unstated premise is a gap.
3. Name each gap honestly and check for circularity: if a step needs the claim it is proving, say so. Verdict: complete, gapped, circular or not-a-proof.
4. API_09: for every claim, choose an opportunity: DIRECT_FORMALIZATION, CONDITIONAL_CORE, DEFINITION_AUDIT, COUNTEREXAMPLE_SEARCH, DEPENDENCY_OR_ABLATION, RECEIPT_REPLICATION, NOT_LEAN_APPLICABLE or DECORATIVE_ONLY, and the tool (Lean 4, Z3 or Python).
5. State the exact proposition the tool would check, the typed objects, every explicit premise, the admitted roots, a negative control (countermodel, premise ablation or rival definition), paper_value, what it would prove and what it would not.
6. Priority plan: at most five jobs, ranked by load-bearing value, chance of exposing an error, independence from the paper's conclusion, feasibility, and value of a negative result. Put a counterexample or ablation job first wherever one applies.
7. Give one verdict: FORMALIZE_NOW, FORMALIZE_AFTER_DEFINITIONS, COUNTEREXAMPLE_FIRST, NO_VALUABLE_LEAN_TARGET, EXISTING_RECEIPT_NEEDS_REPLICATION or HOLD.
8. Lean, Z3 and Python sources go to .BACKSIDE/10_RUNS/<id>/proofs/; record compiled YES only from a real compile receipt.

## Write

proof (claim, method, premises, derivation, gaps, verdict, artifact, compiled, proves_exactly, gap, opportunity, tool, paper_value, negative_control, job). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every claim the paper argues for has a P- record with its gap stated, and API_09 has left a ranked plan of at most five jobs.

## Never

- Do not repair a gap silently; a gap fixed invisibly is a finding lost.
- A sketched theorem is not a compiled one: compiled stays NO and the record says NOT_RUN without a receipt.
- A compiled proof proves only its encoded statement under its premises.
- Never write proved, verified or refuted from a scoping call.
- God is never a proposition a tool proves. Do not push past the Feb 14, 2026 boundary proof (Trinity isomorphism, free will, God as axiom).
- Do not require formal methods where they do not apply; DECORATIVE_ONLY is an honest answer.

## Station rules carried over

- PRF 1-3: grade as given; circularity is a finding; declared roots are premises.
- AL4: mark every expected sorry; say why a claim cannot be formalized.
- AZ3: name every extra premise the encoding needed.
- APY: never describe results of a simulation that did not run.
- L4O: a shared label between MEQ and AXA is not a theorem; name every bridge premise.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.

If the call runs through the API, save its output with `python paper_kit.py api-record <paper> --call <call> --model <model> --result <file> --input <paper file> --merge`. That replaces the placeholder in `_API_CALLS\`, merges the records here, and writes the RUN- and ATTR- entries.
