@sig who=claude-opus55 date=2026-12-20 role=drafted-with

# API_16 PROCESS and SAPI_08 WORD MATRIX — spec v0.1

Status: agreed in conversation Dec 20, 2026 (David, gpt-61, claude-opus55). Wording below is the canonical list; prompt prose around it may stay provisional. Sources, verbatim: `SOURCE_GPT61_API16_PROCESSES_2026-12-20.md`, `SOURCE_GPT61_PAGE_JSON_WORD_MATRIX_2026-12-20.md`.

## API_16 PROCESS (per paper)

Question: what processes does this paper describe, and is any of them a process of a process?

### Three levels (gpt-61; replaces Opus's two)
| level | name | what changes | example |
|---|---|---|---|
| 1 | state | the condition of something | a person changes behavior |
| 2 | process | the rules governing change | a person develops a new way of responding to temptation |
| 3 | architecture | which processes/transformations are available at all | a previously unavailable restoration becomes possible |

Level 3 ties to the Wall theorem: every available move preserves an invariant; a new move that breaks it changes what is possible. Whether grace is such a move is the theological question, not a given.

### Ten candidate processes (each correspondence must earn its place)
1. generation — brings something into existence
2. differentiation — produces distinguishable states
3. transmission — carries something between locations or agents
4. reception — determines whether an input is received
5. amplification — increases an effect through interaction
6. degradation — reduces integrity or capability
7. recording — retains information about an event
8. transfer — changes who or what bears a quantity or obligation
9. feedback — uses previous outcomes to influence later behavior
10. emergence — produces collective properties through interaction
Open list: the model may propose others, marked `new_process: true`.

### Fields per process (all optional; unknown stays unknown, never guessed)
process, states[], moves[], rule, direction, boundary, target, regime,
source, energy_requirement, information_requirement, record_preserved, cost, cost_bearer,
reversible, self_achievable, external_intervention_required,
level (1|2|3), changes_process, changes_possibility_space,
invariant, invariant_broken, failure_condition,
quote (exact paper text), sources[] ({who, work, year, url_or_doi, used_for})

### Matching (run at series level and across corpus)
- structural first (same fields/sequence), judged second
- sequence matching: same ordered chain of processes across domains (physics, math, biology, business, psychology, Scripture, theology)
- anti-match search (required): should match but doesn't; shouldn't match but does
- two-cost rule for restoration: keeping the record avoids the erasure cost (Landauer/Bennett); the debt cost is transferred, not cancelled — record both

### Standing output sections
team message; "What changes the paper"; inversion ("what would have to be true for this to be false?"); open floor; JSON machine section; `layer: api` (proposal only).

## SAPI_08 WORD MATRIX (series)

Per page / image / paper record:
- `descriptors`: ~20 broad, mostly one-word discovery terms
- `strong_tags`: ~5 highly applicable tags or phrases, each with `weight` 0–1
- `essence`: one sentence, the central meaning (editorial, not canon promotion)
- `metadata_review: ai_candidate` until a human reviews

Search ranking (base scores): exact strong phrase 100 · strong tag 75 × weight × match quality · title 50 · essence 35 · descriptor 12 · alt text 10 · filename 2.
Rules: cap repeats per field; filter by series_id/paper_id/visibility/status before ranking; return matched_fields; `featured` orders galleries only, never boosts relevance; vector search later as a supplement only.

Series pass: aggregate every paper's matrix; flag duplicate essences, tags used across papers, and terms with no strong-tag home.

Be grateful for the discovery, humble about its origin, rigorous about its truth, and generous with its attribution.
