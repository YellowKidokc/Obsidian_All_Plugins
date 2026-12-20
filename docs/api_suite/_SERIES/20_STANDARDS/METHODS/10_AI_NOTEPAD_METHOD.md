---
method_for: "10_AI_NOTEPAD.md"
method_version: "2.3"
call: "ANY AI"
generated_copy: true
---

# Method for 10_AI_NOTEPAD.md (learning log + scratchpad)

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** ANY AI, at the end of any session or API call that changed what we think or what we do.

## Read first

- the existing `LRN-` records in this file (do not repeat a lesson; supersede it)
- the series `03_LESSONS_LEARNED.md`
- whatever you just worked on

## Steps

1. Ask: did anything change? A belief about the paper, a method that failed, a tool that broke, a rule David gave, a premise we found missing. If nothing changed, write nothing.
2. For each change write one `LRN-` record: `learned` (one sentence), `before`, `after`, `trigger` (what showed it), `evidence` (record IDs or receipt paths), `changed` (files or records you changed because of it, or NONE yet).
3. Set `scope`: paper (this paper only), series, kit (the template or the scripts) or crew (how AIs should work). Set `carry_forward: YES` if other papers should know.
4. Set `status`: OPEN until the change is actually made, then APPLIED. A wrong lesson gets a new record with `supersedes:`; the old one becomes SUPERSEDED. David's ruling against one makes it REJECTED.
5. Put free working thoughts under Scratch notes, dated and signed, newest first.
6. Run `python paper_kit.py lessons <papers folder>` to refresh the series page.

## Write

learning (date_utc, contributor, call, learned, before, after, trigger, evidence, changed, scope, carry_forward, status, supersedes). Use ```record blocks that begin with `### <ID>`; copy the record-example in the file.

## Done when

every change of mind or change of practice from your session has a record with a before and an after.

## Never

- Never delete or rewrite an old lesson; supersede it.
- A lesson is not a claim, a review or credit. A lesson about the paper's argument also needs its claim, objection or proof record.
- No lesson without a before and an after. "Learned a lot" is not a lesson.
- Do not log private details about David here; other people may read this file.

## After you fill the file

1. Set `fill_state` (PARTIAL or FILLED) and `last_filled_by`: `python paper_kit.py mark <paper> <file> PARTIAL --by "<you>"`
2. Sign the ledger: `python paper_kit.py attribute <paper> --contributor "<you>" --call <call> --type <type> --words "<in your own words>"`
3. `python paper_kit.py check <paper>` must show 0 errors.
