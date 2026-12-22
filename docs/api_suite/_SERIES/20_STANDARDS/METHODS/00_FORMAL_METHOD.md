---
method_for: "00_<id>.FORMAL.md"
method_version: "2.3"
call: "API_11_FORMAL + David"
generated_copy: true
---

# Method for 00_<id>.FORMAL.md (the formal paper)

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_11_FORMAL, then David's ruling. This is the doctoral register of the same paper: same claims, same IDs, stricter form.

## Read first

- 00_<id>.md (the main paper; the formal paper may never claim more than it)
- 12_CLAIMS, 13_DEFINITIONS, 14_EVIDENCE_AND_TESTS, 15_PROOFS, 16_OBJECTIONS, 17_BRIDGES
- 11_SOURCES (references come only from here)

## Steps

1. Abstract: question, contribution, method, result, limit. 150 to 250 words.
2. Definitions section: restate each DEF- used, by ID. No new terms without a new DEF- record in 13.
3. Premises and axioms: every premise named, with its status (axiom, assumed, derived, empirical).
4. Propositions: one per C- record, numbered, each with its claim ID.
5. Proofs and formal status: for each proposition say proved / sketched / open, citing P- records. Never call a sketch a proof.
6. Evidence and falsification: cite E- records and each claim's falsifier. Evidence is not proof; keep them separate.
7. Objections: the strongest one (the /EAST) answered by O- ID.
8. Limits: what the paper does not claim, and where the math stops (the boundary proof is the floor; do not push past it).

## Write

academic prose. Every proposition carries its claim ID. References are S- IDs from 11.

## Done when

every proposition has an ID, a status, a falsifier, and the strongest objection is answered or marked open.

## Never

- Never introduce a claim that is not in 12_CLAIMS. If you need one, add it there first as (C-NEW).
- Never upgrade a status (open to proved) without a P- record in 15.
- Never select or freeze an edition; that is David's ruling in 02/03.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
