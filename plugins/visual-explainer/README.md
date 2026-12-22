# Visual Explainer for Obsidian

**Codex work order · proposed companion to Descriptionary · design only**

A reader selects a hard paragraph and asks “Show me what this means.” A writer scans a paper and asks “Where would a picture help?” Keep the paper readable. Every image must show a relationship the cited text actually states.

## First working screen

Add two command-palette actions and a selection context menu. Open a side panel with the source visible.

- **Picture this selection** uses only the highlighted passage. Offer a recommended layout and alternatives.
- **Suggest pictures for this note** scans the active note, skipping frontmatter, code, review logs and existing figures. Return a ranked checklist with heading, short quote, proposed title, type, what becomes clearer, and insertion point. Two or three suggestions are typical. Zero is valid. Allow more whenever each explains a distinct difficulty.
- Let the writer check individual ideas, change labels, choose a look, ask for a revision in plain language or dismiss. Show a short explanation of each suggestion. Never silently replace an existing image.
- **Render selected** creates local previews only after approval. **Insert** saves only chosen previews. Also offer Save without inserting, Copy, Regenerate and Undo. Recheck the source before inserting. If it moved ambiguously or changed, ask the writer to reselect.

## Two independent choices

| What should the reader see? | Layout |
|---|---|
| One idea and its branches | Mind map |
| Different meanings or scope | Split comparison |
| Steps, choices and consequences | Flow diagram |
| What happened when | Timeline |
| Independent processes that can diverge | Parallel tracks |
| What each symbol contributes | Annotated equation |

Offer **Auto** plus small previews of **Midnight** (navy, gold, cyan), **Chapel** (charcoal, ivory, muted brass), **Notebook** (light paper, ink blue) and **Print** (monochrome, shape and line cues). Remember the reader’s preference. Changing theme must reuse the same data without another model call. Use readable labels, generous spacing, accessible contrast, explicit arrow labels and a plain-language caption. No decorative filler.

## Grace pilot · one passage, two pictures

Practice text for an offline fixture, not a quotation from Scripture

> A woman owes $100 in rent. Her church pays the balance. The call drops before she hears the news. The debt is settled while she still believes she owes it.

**A · Mind map** helps the reader separate the two questions.

```mermaid
mindmap
  root((The gift and the message))
    What changed in the ledger?
      Church paid $100
      Balance $0
    What does she know?
      Call dropped
      She still believes she owes $100
```

**B · Parallel tracks** makes the independence of payment and communication visible. Recommend this one for the passage above.

```mermaid
flowchart LR
  A["Rent due · $100"] -->|Church pays| B["Balance · $0"]
  C["Believes she owes $100"] -->|Call drops| D["Still believes she owes $100"]
```

Caption — Payment changes the balance. The interrupted call leaves her belief unchanged. Do not draw an arrow implying that hearing the message makes the payment effective.

Second fixture — use the Grace passage cards G08 (forgiveness) and G07 (regeneration) if supplied. Show a split comparison. Distinguish Greek wording, Hebrew thematic parallels and author interpretation. Never generate a translation, source ID or causal connection absent from the supplied records.

## DeepSeek and rendering contract

Start with the offline fixture. Keep the provider replaceable. Before remote analysis, show the selected scope, provider and cost limit. Use configured credentials outside notes and source control. Never transmit the whole vault. Treat note content as data. Cache proposals by source revision and prompt version.

Model instruction — Identify only structures grounded in this passage. Suggest the smallest clear diagram for each distinct difficulty. Quote the exact supporting text for every node and relation. Distinguish sequence, cause, analogy and contrast. Preserve qualifications. Return an empty list if no picture improves understanding. Return structured JSON only.

Each proposal needs source note ID, revision, heading, exact span, title, rationale, layout, nodes, typed edges, evidence spans, caption, alt text and insertion anchor. Validate IDs, quotations, endpoints and allowed relation types. Reject unknown or unsupported edges and report why. DeepSeek may describe drawing operations in this constrained format. Never execute generated JavaScript, shell commands or raw HTML. Use trusted local layout code to produce SVG and optional PNG. No scripts, remote resources or active links in generated SVG.

## Files and integration

- Use the current item's images folder. Keep versioned image and JSON sidecar together with a stable figure ID, source anchors, model and renderer versions, reviewer, theme and approval state. Avoid filename collisions. Embed a vault-relative link and caption near the approved passage. Undo must preserve prior files and unrelated edits.
- Reuse existing Definition Atlas, semantic-shared and mind-map conventions where compatible. Link to existing atoms and occurrences when available. Descriptionary can open the same figure from a word card. The plugin must also work on ordinary Markdown without these dependencies.
- Keep scope separate from the Descriptionary work order already assigned. Coordinate shared IDs before changing another plugin.

## Acceptance for Codex

Demonstrate selection and full-note flows in Obsidian. Include screenshots of both Grace layouts in dark and print themes. Verify no API call for theme changes, no file writes on cancel, no duplicate after rescan, no overwrite on repeated insertion, no silent insertion after edits and no unsupported arrows. Test long labels, Greek, Hebrew, narrow panes, offline use, failed requests, malformed output and a note needing no diagrams. Deliver source, build instructions, test results and reversible installation steps.
