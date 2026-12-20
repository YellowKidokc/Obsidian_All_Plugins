---
method_for: "19_FAQ_AND_SPOKEN.md"
method_version: "2.3"
call: "API_12_PLAIN"
generated_copy: true
---

# Method for 19_FAQ_AND_SPOKEN.md

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_12_PLAIN (the same call also fills `00_<id>.PLAIN.md`)

## Read first

- 00_<id>.md (the main paper)
- 00_<id>.PLAIN.md, if already filled
- 12_CLAIMS
- 16_OBJECTIONS (the questions people actually ask usually live there)

## Steps

1. Write FAQ entries. Each answer is short and cites the claim IDs it rests on, e.g. (C-004).
2. Turn the hardest objection into an FAQ entry and answer it honestly, including what would prove us wrong.
3. Write the spoken/YouTube version: hook, question, three beats, close. Read it aloud once in your head; cut anything that only works on paper.

## Write

prose with claim IDs. Use ```record blocks that begin with `### <ID>` only where the file's record-example shows one.

## Done when

a listener with no background could explain the paper back after hearing the spoken version.

## Never

- Never drop a truth condition, negation, boundary or kill condition to make it simpler.
- Never compete with the main paper as the authority; if they disagree, the paper wins and you log the gap in 03.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> FILLED --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
