---
method_for: "00_<id>.PLAIN.md"
method_version: "2.3"
station_source: "HSL"
call: "API_12_PLAIN"
generated_copy: true
---

# Method for 00_<id>.PLAIN.md (the plain paper)

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_12_PLAIN. This is the high-school register of the same paper: same claims, same IDs, plain words.

## Read first

- 00_<id>.md (the main paper)
- 12_CLAIMS and each claim's falsifier
- 16_OBJECTIONS

## Steps

1. Read the whole main paper first and list its sections and claims. Only then write.
2. Open with the Human Anchor the main paper already uses. Do not invent a new story, example or analogy the main paper does not contain.
3. State the question in one sentence a 16-year-old would ask.
4. Answer it step by step. One idea per paragraph; put the claim ID after each step, e.g. (C-004).
5. "How we could be wrong": each main claim's falsifier in plain words.
6. "What this does not say": the boundaries.
7. Keep the main paper's section order. Write at or below a 9th-grade reading level: short sentences, common words, one idea at a time.
8. Every word above that level goes to 13_DEFINITIONS with a simple definition and a verbatim quote (standing DRAFT).
9. Add a short Notes section: what you dropped, merged or flagged, and any claim whose plain wording worries you, quoted exactly.
10. End with one sentence that carries the whole paper.

## Write

short plain prose, about 600 to 1,200 words.

## Done when

someone with no background could explain the paper back, including how it could be wrong.

## Never

- Never drop a falsifier, boundary or kill condition to make it simpler.
- Never add a claim the main paper does not make.
- A thin honest layer beats a fat inventive one. If the paper is short, the plain paper is short. Never pad.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
