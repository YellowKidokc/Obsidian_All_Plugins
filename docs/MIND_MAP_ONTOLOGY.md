---
id: SPEC.MIND_MAP_ONTOLOGY
type: spec
status: proposed
created: 2026-12-20
---

# Mind Map Ontology: objects, connections, maps, and which API call makes each

@sig who=david date=2026-12-20 role=author
@sig who=gpt-61 date=2026-12-20 role=drafted-with
@sig who=claude-opus55 date=2026-12-20 role=drafted-with

One knowledge base. Hundreds of possible maps. Every reader chooses their own path.
The mind map is not drawn. It is generated from the objects and connections that the API calls already produce. Same data, two front ends: this framework's pipeline (cheaper, batch) and Obsidian (graph, Bases, backlinks). Either can read it.

## 1. Objects (every point on the map)

Every object gets a permanent ID and these fields: `id`, `class`, `title`, `order` (0-4), `status` (derived | converged | open | fitted | broke), `plain` (ninth-grade explanation that does not use the word being defined), `source`, `@sig`.

| Class | Objects |
|---|---|
| Foundational | God, axioms, laws, principles |
| Language | words, definitions, etymology, synonyms, symbols |
| Reasoning | questions, answers, premises, predicates, conclusions |
| Architecture | ontology, truth orders, domains, classifications |
| Mathematics | equations, variables, proofs, derivations |
| Scripture | books, chapters, verses, people, events, prophecy |
| Evidence | experiments, observations, statistics, testimony |
| Academic | papers, authors, citations, institutions, theories |
| Apologetics | objections, rebuttals, counterexamples |
| Worldviews | religions, philosophies, competing explanations |
| Personal | stories, experiences, illustrations |
| Media | images, videos, audio, diagrams |
| Historical | events, discoveries, timelines, intellectual history |
| Review | corrections, contradictions, uncertainties, failures |

Truth order (from the architecture, Master Equation sheet v4.3): 0 God · 1 Formal (logic + math) · 2 Empirical · 3 Historical · 4 Personal.

## 2. Connections (an edge must say WHY)

```
defines  depends_on  derived_from  supports  contradicts  qualifies  illustrates
presupposes  corresponds_to  independently_confirms  predicts  fulfills  cites
challenges  replaces  revises  belongs_to
```

Every edge record: `from`, `to`, `type`, `justification`, `source`, `reviewer`, `date`, `status`, plus two fields from the architecture:
- `operation`: derivation | investigation | convergence | inversion | uniqueness
- `crossing`: `from_order -> to_order` when the edge crosses truth orders (required; a crossing with no justification is flagged)

Tags help find things. Edges let us rebuild the reasoning.

## 3. Which API call produces what

### Paper calls (per paper, in `02_API\`, prefix `API_`)

| Slot | Creates objects | Creates edges |
|---|---|---|
| API_01_CLAIMS | Reasoning: claims, premises, conclusions | depends_on, presupposes |
| API_02_DEFINITIONS | Language: terms, etymology, Greek/Hebrew | defines, qualifies |
| API_03_PROOFS | Mathematics: proofs, derivations | derived_from |
| API_04_EVIDENCE | Evidence | supports, independently_confirms |
| API_05_ADVERSARY | Apologetics: objections, counterexamples | challenges, contradicts |
| API_06_ORBITS | Historical / Scripture: people, places, things, events | belongs_to, fulfills |
| API_07_BRIDGES | (none new) | corresponds_to (cross-domain) |
| API_08_AXIOMS | Foundational | presupposes, derived_from |
| API_09_FORMAL_SCOPE | Review: boundaries, what is NOT claimed | qualifies |
| API_10_REVIEW | Review: corrections, failures | revises, replaces |
| API_11_FORMAL | Academic: citations, lineage | cites |
| API_12_PLAIN | fills the `plain` field on every object; Personal: stories | illustrates |
| API_13_MEQ | sets `order` and Law on objects | corresponds_to (to the Ten Laws) |
| API_14_CONSILIENCE | (none new) | independently_confirms (within the paper) |

### Series calls (across papers, in `_SERIES\30_API_RUNS\`, prefix `SAPI_`)

| Call | Does |
|---|---|
| SAPI_IDENTITY | merges the same object across papers into one permanent ID |
| SAPI_CROSSLINK | edges between papers (depends_on, supports, corresponds_to) |
| SAPI_CONTRADICTION | finds contradicts edges nobody declared |
| SAPI_DEPENDENCY | rolls up: if this claim fails, what falls |
| SAPI_CONSILIENCE | independent lines converging across papers and orders |
| SAPI_WORLDVIEW | runs rival unifiers against the same objects (the uniqueness column) |
| SAPI_QUESTIONS | builds the question map: every question and where it was answered |
| SAPI_WORD_MATRIX | term-by-term matrix across the series (spec pending; David is working it out) |

## 4. Maps (views, generated from the same data)

Question · Argument · Ontology · Truth (orders x four questions) · Derivation · Consilience · Scripture · Definition · Worldview · Academic · Contradiction · Dependency · Chronological · Discovery (how our thinking changed) · Cross-Domain · Media · Personal Journey · Unanswered Questions.

A map is a filter over objects + edge types. New map = new filter, not a new database.

## 5. Public vs research

Public: explore, follow evidence, compare worldviews, see published objections and corrections, remove a premise and see what falls.
Research only (protected in the data, not just hidden in the interface): unpublished contradictions, missing supporting papers, circular reasoning, AI review comparison, unpublished work, work orders, adversarial runs, proposing edges, approving canon.

## 6. The one feature above all: "Show me how you got here"

Click any claim and get: explain simply · original question · every premise · trace back to God IS · the math · the Scripture · independent evidence · strongest objection · who disagrees · what if this is false · how our understanding changed · everything that depends on it.

**Rule: never a dead end.** Every claim has a path backward to its foundation, forward to its consequences, sideways to related domains, outward to independent examination. Where support runs out, show the boundary.

## 7. Reading levels

Two papers, three experiences: ninth grade = the story; college = the mind map; PhD = the formal paper. The college level is the map itself, so no third paper.

## 8. Palettes (shared architecture, own colors)

Consilience: gold · God IS: brown and antique gold · Logos Papers: their established look · others: later (blue, green).
