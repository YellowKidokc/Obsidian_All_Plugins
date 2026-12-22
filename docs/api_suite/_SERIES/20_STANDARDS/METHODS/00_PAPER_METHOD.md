---
method_for: "00_PAPER"
method_version: "2.3"
call: "MANUSCRIPT: David + drafting AI"
generated_copy: true
---

# Method for 00_PAPER

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** MANUSCRIPT: David + drafting AI

## Read first

- Prior papers listed under Needs
- 12_CLAIMS (if already extracted)
- 05_TANGENTS
- 11_SOURCES

## Steps

1. Fill each heading of the shell in order: Human anchor, The question, Principle revealed, The Jesus story, Core insight, Where the math stops, Truth bomb, Card.
2. Formal or technical sections use academic voice; the narrative spine follows the Theopoetic order above.
3. After every sentence that carries a load-bearing claim, write its ID in brackets, e.g. (C-004). If the claim has no ID yet, write (C-NEW) and the claims call will assign one.
4. Say plainly in Where the math stops what the paper does not claim.

## Write

prose, not records. Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every heading has prose and every load-bearing sentence has a claim ID.

## Never

- Do not paste AI review notes into the paper; they go to 03_REVIEW_AND_RULINGS.
- Do not freeze or select an edition; that is David's ruling in 02/03.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
