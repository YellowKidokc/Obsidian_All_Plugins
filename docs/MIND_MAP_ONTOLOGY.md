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

**Classification is five separate axes, never one box** (correction from gpt-61's review, 2026-12-20). One proposition can be a claim by kind, in theology by domain, a premise in one derivation and a conclusion in another, and disputed by status, all at once.

| Axis | Values | Per object or per use? |
|---|---|---|
| 1. Identity + kind | permanent `id`; kind: claim, definition, question, answer, derivation, equation, source, verse, event, person, story, media, worldview | per object |
| 2. Domains | one or more of the classes below | per object |
| 3. Role | premise, conclusion, evidence, interpretation, objection, illustration, definition-use | **per occurrence**: the same object takes different roles in different places |
| 4. Status | derived, converged, open, fitted, broke, disputed, corrected, superseded (versioned, with date) | per object, versioned |
| 5. Typed relations | section 2, each with provenance | per edge |

Every object also carries: `title`, `order` (0-4), `plain` (ninth-grade explanation that does not use the word being defined), `layer` (api | framework), `source`, `@sig`.

A source is not "evidence" by itself. It becomes evidence for one claim, under a stated interpretation, through one reviewed `supports` edge.

Domains (axis 2):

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

## 1b. Primitives: four questions plus three structures (2026-12-20)

@sig who=claude-opus55 date=2026-12-20 role=edit
@attr credit=gpt-61 for=structure ref=PRIMITIVES note=state_difference_interaction_direction_and_three_missing_structures

The four questions (existence = state, distinction = difference, relation = interaction, orientation = direction of change) yield only **persistence**. Three more structures are required, and every object or bridge that uses them must name them:

| Structure | Gives | Object kind |
|---|---|---|
| Boundary / partition (inside vs outside; allowed vs forbidden) | constraint, outside intervention | `environment` (a shared, named scope several claims can point to) |
| Target / reference state (what "toward" and "restoration" mean) | restoration | `purpose`; edge `fulfills` runs up toward it |
| Regime change vs change within a regime | transformation; justification (new frame, idempotent) vs sanctification (flow) | field `regime: within | change` on operator objects |

Also new: object kind `perspective` (a named map: which objects and edge types it exposes, and why).

**Gate, Law 9:** conservation in physics comes from a symmetry (Noether). Law 9's moral conservation stays marked *analogy* until a symmetry of moral action is named and stated. `@todo who=crew due=open` name the symmetry.

## 2. Connections (an edge must say WHY)

```
defines  depends_on  derived_from  supports  contradicts  qualifies  illustrates
presupposes  corresponds_to  independently_confirms  predicts  fulfills  cites
challenges  replaces  revises  belongs_to  fulfills
```

Every edge record: `from`, `to`, `type`, `justification`, `source`, `reviewer`, `date`, `status`, plus two fields from the architecture:
- `operation`: derivation | investigation | convergence | inversion | uniqueness
- `crossing`: `from_order -> to_order` when the edge crosses truth orders (required; a crossing with no justification is flagged)
- `layer`: api | framework, plus `promoted_by` and `promoted_date` once it passes the gate
- `independently_confirms` must also say **why** the confirmation is independent, or it is flagged

## 2b. API vs framework: the gate

API output is a proposal. The framework is what we stand behind. **Nothing moves from api to framework automatically.** An API run suggests objects and edges (`layer: api`); crew review promotes them (`layer: framework`, `promoted_by`, `promoted_date`); David rules only where the crew disagrees. Public maps show framework only. Research mode shows api proposals in a different color. The promotion queue (api proposals awaiting review, ranked by how much framework they touch) is the crew's work-order list. An API run is measured by how many of its proposals get promoted.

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
| **API_15_CONNECTION_MAP** | the full object inventory with every occurrence and its role (see `API_15_CONNECTION_MAP.md`) | every typed edge in the paper, with provenance |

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

**Rule: never a silent dead end.** Every substantive object exposes its foundations, consequences, relationships and available examination. Where no further support or connection exists (a primitive axiom, an original source, an open question, an unsupported claim), make that boundary visible and say what kind of boundary it is.

## 7. Reading levels

Two papers, three experiences: ninth grade = the story; college = the mind map; PhD = the formal paper. The college level is the map itself, so no third paper.

## 8. Palettes (shared architecture, own colors)

Consilience: gold · God IS: brown and antique gold · Logos Papers: their established look · others: later (blue, green).

---

*Be grateful for the discovery, humble about its origin, rigorous about its truth, and generous with its attribution.* This line sits at the foot of every map page.
