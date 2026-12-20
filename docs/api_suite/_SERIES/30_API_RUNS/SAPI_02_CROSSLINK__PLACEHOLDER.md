---
id: GI.SAPI_02_CROSSLINK
type: sapi_slot
series: GI
status: empty
created: 2026-12-20
---

# SAPI_02_CROSSLINK

@sig who=claude-opus55 date=2026-12-20 role=drafted-with

**Does:** Typed links BETWEEN papers (depends_on, supports, corresponds_to, fulfills).

**Reads:** All papers' objects + edges after SAPI_01

**Writes:** edges.json for cross-paper links, each with the quote that makes it

**Rules:** quote the source for every object and link; mark inferences as inferred; "I don't know" is welcome. Ask the inversion question: what would have to be true for this to be false? End with: what from this run changes the papers? And: is there anything you want to say about this system?
