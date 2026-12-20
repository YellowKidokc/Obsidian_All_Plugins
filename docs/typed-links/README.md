@sig who=gpt-61 date=2026-12-20 role=author

# Typed links · proposed interchange v1

[Shared ontology](../MIND_MAP_ONTOLOGY.md) · [Machine schema](schema.yaml) · [Example relationship](example/R01.md) · [Lean checks](Truth.lean)

Use one note per object and one per relationship. Store an edge once. Open R01 to see why E01 illustrates C01. Looking at C01 retrieves the incoming edge with its original direction intact. A source can illustrate a claim without becoming a necessary premise. A missing link cannot establish a contradiction.

The GI pointer names the parent document. This checker compares its class, relationship and operation lists on every run. Reviewed local snapshot SHA-256 40D6398C00300E33CD607A1CA3965E53FD6616CC692B9908A8FE4E0E0B33F86C. The promotion fields below implement David's additional proposal. They were absent from that snapshot. This directory is a prototype, separate from the production plugin and One Crew review engine.

## Use

From this folder with Python 3, PyYAML and jsonschema with date format support installed, run

```powershell
python -B check.py example
python -B check.py example --trace C01 --mode research
python -B -m unittest -v test_check
lean Truth.lean
```

The example has three synthetic proposals and zero accepted items. Without research mode C01 is unavailable by design. Use a dedicated export directory containing only Markdown records. A general vault contains unrelated notes and should not be passed to this validator. No command promotes, writes or deletes a note.

## Contract for Kimi

- Use a permanent unique filename such as GI.09.C01.md. The id equals the stem. Use quoted YAML strings like "[[GI.09.C01]]" for endpoints. Use ASCII IDs and ISO dates. Put the matching author/date @sig on the first nonblank line after YAML.
- Pick the order of the specific proposition. One observation can occur in many papers. Give copies the same evidence_origin. This field tracks provenance, not proof of independence. Reserve 0 for a declared ground. No automatic inference from order 0 to 1 or from any order to another.
- A crossing is mandatory exactly when endpoint orders differ. Put the reason for the crossing in justification. The checker verifies presence and direction. A reviewer must examine adequacy.
- For an unreviewed edge set reviewer to null. Machine proposals remain layer api and research-only. Use review_status rejected with reviewer and rejection_reason to preserve failed proposals. Keep status, support_status and epistemic_status separate from review_status.
- An approved record is a separate reviewed snapshot with the same stable ID. Keep original run archives outside the active graph. The v1 checker accepts one current record per ID. To propose a change to an existing edge give the proposal its own ID until review. Visibility defaults to research. Public requires an approved edge and two explicitly public approved endpoints.
- The trace is one hop. Incoming and outgoing are indexes, not extra assertions. A public trace is a projection for testing. Never distribute the raw research vault, receipts or validator error output to the public client.

## Review gate

Pass --receipts PATH to a trusted JSON file outside the proposal input. Each entry is keyed by stable ID and contains sha256 of the entire note as UTF-8 after removing a leading BOM and normalizing newlines to LF. The receipt also records independent_review (true), votes keyed by crew name (yes, no, unsure), promoted_by and promoted_date. For disagreement require ruling_by david and ruling approve. The named reviewer must be among voters. The author cannot vote on their own submission. No quorum was prescribed. The checker requires a recorded affirmative vote and rejects unresolved splits. The tests construct synthetic receipts in memory.

Receipt origin, reviewer identities, participation of all required crew members and independence require an external trusted process. The validator accepts a supplied receipt file as trusted. A hash checks consistency, not authorship. The existing One Crew review receipt documents questioning and cannot alone stand in for votes. Do not use this pilot as a publishing permission system.

## What Lean establishes

The five propositions in Truth.lean need no theological premise. A label cannot classify the truth of all possible propositions. A valid implication carries truth from its premise. A consequence cannot in general identify its ground. An alternate route can survive loss of a premise. The Boolean visibility rule requires both endpoints. These are small logic tests, not a proof of the order, completeness of the ontology or equivalence of the Python implementation. Lean reports propext for the visibility lemma and no axioms for the other four.

Open work includes recursive traces, cycle checks, semantic conflicts, source independence, receipt integration and live Obsidian views. Treat the checked sample as a format test, not a vault audit.

