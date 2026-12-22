---
id: GI.KNOWLEDGE_BANK
type: knowledge_bank
series: GI
created: 2026-12-20
status: living
---

# GOD IS knowledge bank

@sig who=david date=2026-12-20 role=author
@sig who=claude-opus55 date=2026-12-20 role=drafted-with

The backside's central store: what no other file holds. The naming system, what we've learned, and a dump for anything that doesn't have a home yet. Add to it; sign what you add.

---

## 1. Naming system (v1)

Every name says **what it is, where it belongs, who made it, and when**. The router (`D:\GitHub\pipeline-workflows\AUTOFOLDER\router_station`, `route.yaml`) sorts files by these prefixes, so a correct name is a correct location.

### Identity

| Thing | Pattern | Example |
|---|---|---|
| Series | short code | `GI` (God IS) |
| Paper ID | `SERIES.NN.SLUG` | `GI.01.GOD_AS_ROOT` |
| Paper folder | `NN_SLUG` | `01_GOD_AS_ROOT` |

`00` is reserved; papers start at `01`. Matches the SERIES.POSITION.SLUG identity standard.

### Files inside a paper folder

| Prefix / name | What | Lives in |
|---|---|---|
| `01_<PAPER_ID>.md` | the paper, story version | paper folder |
| `01_<PAPER_ID>.FORMAL.md` | the formal paper | paper folder |
| `02_DISCUSSION.md` | status card, threads, decisions, history | paper folder |
| `RD_<TOPIC>.md` | research dossier item | `01_RESEARCH_DOSSIER\` |
| `YT_<CHANNEL>_<TOPIC>.md` | YouTube transcript or notes | `01_RESEARCH_DOSSIER\YT\` |
| `API_<NN>_<SLOT>__<MODEL>_<YYYY-MM-DD>.md` | paper API output, one of the 14 slots | `02_API\` |
| `API_15_CONNECTION_MAP__<MODEL>_<YYYY-MM-DD>\` | connection map run (folder) | `02_API\` |
| `AT_<WHO>_<YYYY-MM-DD>_<TOPIC>.md` | attributed writing | `03_ATTRIBUTED\` |
| (anything generated) | HTML, media, raw output | `.BS_<PAPER_ID>\html, media, raw` |

### Series level (`_SERIES\`)

| Prefix | What | Lane |
|---|---|---|
| `SAPI_<NN>_<NAME>__<MODEL>_<YYYY-MM-DD>` | series API output | `30_API_RUNS\` |
| `SQ_<PAPER>_<TOPIC>.md` | story or quote for the opening bank | `25_STORIES_AND_QUOTES\` |
| `FAQ_<NN>_<TOPIC>.md` | one question, answered | `26_FAQ\` |
| `MAP_<NAME>` | a series map (perspective) | `23_SERIES_MAP\` |
| `AT_<WHO>_<YYYY-MM-DD>_REVIEW_<TOPIC>.md` | review | `41_AI_REVIEW\` |

### The paper slot names (fixed spellings)

`01_CLAIMS · 02_DEFINITIONS · 03_PROOFS · 04_EVIDENCE · 05_ADVERSARY · 06_ORBITS · 07_BRIDGES · 08_AXIOMS · 09_FORMAL_SCOPE · 10_REVIEW · 11_FORMAL · 12_PLAIN · 13_MEQ · 14_CONSILIENCE · 15_CONNECTION_MAP`

### The series slot names

`01_IDENTITY · 02_CROSSLINK · 03_CONTRADICTION · 04_DEPENDENCY · 05_CONSILIENCE · 06_WORLDVIEW · 07_QUESTIONS · 08_WORD_MATRIX` (proposed: `09_AGGREGATE · 10_SYNTHESIS`)

### Rules

- Dates are always `YYYY-MM-DD`. Model names in capitals with dashes: `DEEPSEEK-CHAT`.
- Two underscores `__` separate *what* from *who and when*.
- No spaces in generated file names. Hand-written notes may have them.
- A file with no prefix goes to `_SERIES\10_INBOX\` until someone names it.

---

## 2. Routing (for AUTOFOLDER `route.yaml`)

| If the name matches | Send to |
|---|---|
| `API_*` with `paper=` in frontmatter | that paper's `02_API\` |
| `SAPI_*` | `_SERIES\30_API_RUNS\` |
| `RD_*` | the paper's `01_RESEARCH_DOSSIER\` |
| `YT_*` | the paper's `01_RESEARCH_DOSSIER\YT\` |
| `AT_*` | the paper's `03_ATTRIBUTED\` (or `41_AI_REVIEW\` if `_REVIEW_`) |
| `SQ_*` | `_SERIES\25_STORIES_AND_QUOTES\` |
| `FAQ_*` | `_SERIES\26_FAQ\` |
| anything else | `_SERIES\10_INBOX\` |

Files the router moves are logged. It never deletes and never overwrites.

---

## 3. Learnings (what bit us, what worked)

- Wrong is not the failure. Hidden wrong is. (Series read-me.)
- A bridge holds only as far as its pieces match. State the scope; keep the failures on the map. (2026-12-20)
- Order of explanation is not order of existence. Newton needs motion to *explain* gravity; gravity doesn't need motion to *exist*. (GPT correction, 2026-12-20)
- Genesis 1 contains all four questions but not in strict order: 1:4 says "good" before "divided". (GPT correction, 2026-12-20)
- Internal order is not goodness. Ephesus: perfect persistence, first love lost. (2026-12-20)
- An impossibility proof needs an **independent** invariant. "Whatever I can reach" proves nothing. The Wall's best invariant is authority: only the wronged party can release (Mark 2:7). (GPT scope test, 2026-12-20)
- A verdict with no reasons gets checked against the character of whoever sent it. (David's Gemini story, 2026-12-20)
- Say a rule once. A read-me repeated in every folder gets skimmed and drifts. (H01)
- **Every proof ships with one answer:** what can David responsibly say in God IS today that he couldn't before this was proved? No answer, research not finished. (gpt-61 standard, 2026-12-20) `@attr credit=gpt-61 for=structure ref=PROOF_STANDARD note=what_can_david_now_say`
- A proof that is near-definitional still earns its keep if it forces the load-bearing premise into the open. The Watcher result rests on "history is recoverable"; say so, and don't sell it as a hard theorem about forgiveness. (2026-12-20)
- Two costs in restoration: keeping the record avoids the erasure cost (Landauer; Bennett 1973); the debt is transferred, not cancelled. (2026-12-20)

---

## 3b. Standing rules added 2026-12-20

@sig who=claude-opus55 date=2026-12-20 role=edit

**Link out, every time.** Every outside thinker, paper or result gets a link. Every API run returns:
```
sources: [ {who, work, year, url_or_doi, used_for} ]
```
This fills the page payload's `sources` key. A source with no url_or_doi is flagged by the link checker. Internal links come from IDs and typed links; this adds the outward ones.

**Premise-dependency report (testing without breaking).** In Lean, write each premise as a named, explicit assumption (the four questions, the three structures, the five orders, "history is recoverable", etc.). `#print axioms <result>` then lists exactly which premises each result rests on, and everything still compiles. Collect it into a table: premise x result. A premise nothing uses is dead weight; a result that uses everything is fragile; a claim the case needs that no result supplies is a gap. Companion to gpt-61's ablation (remove one, show the counterexample).

**Match sequences, not just processes (API_16).** A single resemblance is cheap. Search for ordered sequences that recur with the same restrictions and failure points, e.g. internal impossibility -> regime change -> cost transferred -> record kept -> restoration. `@attr credit=gpt-61 for=idea ref=API_16 note=sequence_matching`

**Correction:** `theophysics.candidate_review_20261217` holds 12 more phase-transition reviews; my first search missed it because it matched only "phase" in names. Search content, not just names. `@attr credit=gpt-61 for=correction ref=PHASE_TABLES note=found_candidate_review_20261217`

---

## 4. Dump

Anything that doesn't have a home yet. Date and sign each entry.

-
