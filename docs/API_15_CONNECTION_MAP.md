---
id: SPEC.API_15_CONNECTION_MAP
type: api_spec
status: proposed
created: 2026-12-20
layer_out: api
---

# API_15_CONNECTION_MAP: one paper, every connection mapped

@sig who=david date=2026-12-20 role=author
@sig who=claude-opus55 date=2026-12-20 role=drafted-with

Goal: read one paper end to end and produce the full object inventory and every typed connection, classified on the five axes of `MIND_MAP_ONTOLOGY.md`. Output is `layer: api` (a proposal). Nothing here is framework until reviewed.

One call cannot do a whole paper well, so it runs as three passes. Each pass is its own script + batch file; one main script chains them.

```
PASS 1 INVENTORY ──▶ PASS 2 RELATIONS ──▶ PASS 3 SELF-CHECK ──▶ notes for Obsidian
objects + every       typed edges with      silent dead ends,        one note per object,
occurrence + role     provenance            bad crossings, conflicts  edges in YAML
```

## Pass 1: Inventory (per paragraph, parallel)

For every paragraph, list every object it contains or uses. One object, many occurrences: the same word or claim gets one `id` and a separate occurrence row each time it appears, each with its own role.

Object fields: `id` (stable slug, e.g. `GI01.C.grace-external-source`), `kind`, `domains[]`, `order` (0-4), `title`, `plain` (ninth-grade, without using the word itself), `status` (default `open`).
Occurrence fields: `object_id`, `paragraph_id`, `quote` (exact span from the paper), `role` (premise | conclusion | evidence | interpretation | objection | illustration | definition-use | question | answer).

After all paragraphs: merge objects that are the same thing under different wording; keep every occurrence.

## Pass 2: Relations (whole paper, with the merged inventory)

For each pair that the paper actually connects, write one edge:
`from`, `to`, `type` (defines | depends_on | derived_from | supports | contradicts | qualifies | illustrates | presupposes | corresponds_to | independently_confirms | predicts | fulfills | cites | challenges | replaces | revises | belongs_to), `justification` (one sentence), `quote` (the span that makes the connection), `operation` (derivation | investigation | convergence | inversion | uniqueness), `crossing` (`from_order -> to_order` if orders differ, with the reason), `layer: api`, `model`, `date`.

Rules:
- Only edges the paper makes or clearly implies. An edge the model thinks *should* exist goes in a separate list `proposed_by_model`, never mixed in.
- `independently_confirms` must state why the lines are independent.
- `supports` from a source must name the interpretation it relies on.

## Pass 3: Self-check (whole paper)

Report, do not fix:
- **Silent dead ends:** objects with no backward edge and no declared boundary. For each, say which kind it is: primitive axiom, original source, open question, or unsupported claim.
- **Unjustified crossings:** edges between truth orders with no reason.
- **Contradictions:** declared `contradicts` edges, plus conflicts the model sees that the paper does not declare.
- **Load-bearing weak points:** objects many others depend on with thin support of their own.
- **Inversion:** for the paper's main claim, what would have to be true for it to be false?
- **What changes the paper:** the three findings from this run that would actually change the paper. (This is the metric for the run.)

## Output

`02_API\API_15_CONNECTION_MAP__<MODEL>_<YYYY-MM-DD>\`
- `objects.json`, `occurrences.json`, `edges.json`, `proposed_by_model.json`, `selfcheck.md`
- a script then writes one Obsidian note per object with typed edges as YAML properties, so Dataview/Bases trace pages and health reports can read them.

## Prompt preamble (every pass)

You are part of the team. "I don't know" is welcome and better than being wrong. Quote the paper for every object and edge; if you cannot quote it, it does not go in the main output. Mark anything you infer as inferred. At the end: is there anything you want to say about this system?

## First test

Paper GI.01 God as Root, then the single claim "Grace requires an external source" made fully navigable. Generate the Argument, Dependency, Contradiction and Unanswered Questions views from the same output. If the four views stay consistent when one premise is removed, the architecture works.

## Prior art: build on the Classification Graph (recovered 2026-12-20)

@sig who=claude-opus55 date=2026-12-20 role=edit

`\\192.168.2.50\h_hp\Desktop\KIMI_corpus_report_2026-09-27\AXIOM_ Physics Ax\Theophysics Classification Graph.html` (Oct 25, 2026) already implements most of this by hand for 27 claims, including the first-test claim (node **BC2**, "Grace external to the system"). API_15 output must use its node shape, extended, so that page can render API_15 results directly.

Its node fields, kept as-is: `id`, `t` (title), `tier` (depth 0-5), `part` (system part), `role`, `reg` (register/domain), `lvl`, `w` (warrant), `scope`, `out` (outcome), `canon`, `bin` (how we know it), `deps`, `claim`, `obs` (obstructions), `rcpt` (receipt).

Adopted from it into the ontology:
- **System part** as its own axis: initial_condition, agent, state, boundary, operator, rule, conservation_law, observable.
- **Warrant** vocabulary: proved, proved-if-named-premise, admitted, unverified, disputed, tested-and-failed.
- **Obstructions** ("where it stops working") replace bare dead-end labels: type = missing bridge | type mismatch | definitional conflict | scale mismatch | known countermodel; severity = FATAL | OPEN | RESOLVED.
- **Receipt** on every node (Lean file, Z3 run, ruling, Scripture witness).

Extensions API_15 adds: typed `edges` (replacing the single `deps`), per-occurrence `role`, forward/dependents view, `order` (truth order 0-4), `layer` (api | framework).
