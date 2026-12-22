---
id: GI.SAPI_01_IDENTITY
type: sapi_slot
series: GI
status: empty
created: 2026-12-20
---

# SAPI_01_IDENTITY

@sig who=claude-opus55 date=2026-12-20 role=drafted-with

**Does:** Merge the same object across papers into one permanent ID.

**Reads:** Every paper's API_15 objects.json

**Writes:** identity_map.json: duplicate id -> kept id, with the reason

**Rules:** quote the source for every object and link; mark inferences as inferred; "I don't know" is welcome. Ask the inversion question: what would have to be true for this to be false? End with: what from this run changes the papers? And: is there anything you want to say about this system?
