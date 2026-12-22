---
id: GI.SERIES.SAPI.README
type: readme
created: 2026-12-20
---

# Series API calls (SAPI_)

@sig who=claude-opus55 date=2026-12-20 role=drafted-with

Run after the papers have their API_15 connection maps. Order matters: 01 and 02 first, the rest read their output.

| Slot | Does |
|---|---|
| SAPI_01_IDENTITY | Merge the same object across papers into one permanent ID. |
| SAPI_02_CROSSLINK | Typed links BETWEEN papers (depends_on, supports, corresponds_to, fulfills). |
| SAPI_03_CONTRADICTION | Find contradicts links nobody declared, across the whole series. |
| SAPI_04_DEPENDENCY | Roll up: if this claim fails, what falls, series-wide. |
| SAPI_05_CONSILIENCE | Independent lines converging across papers and truth orders. Each must say WHY the lines are independent. |
| SAPI_06_WORLDVIEW | Run the rival unifiers (physicalism, panpsychism, idealism, Russellian monism, + others from WORLDVEIW\00_CANONICAL_WORLDVIEWS) against the same objects. The uniqueness column. |
| SAPI_07_QUESTIONS | Build the question map: every question the series asks and where it is answered. |
| SAPI_08_WORD_MATRIX | Term-by-term matrix across the series. Spec pending: David is working it out. |

Output naming: `SAPI_<NN>_<NAME>__<MODEL>_<YYYY-MM-DD>\`. Everything produced is `layer: api` until the crew promotes it. Spec: `D:\GitHub\Obsidian_All_Plugins\docs\MIND_MAP_ONTOLOGY.md`.
