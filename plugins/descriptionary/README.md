# Descriptionary for Obsidian

Explore the theological dictionary in a read-only tab. Open an **ST ·** source note or a **Search/… in context** study and choose **Descriptionary → Open term study** in the command palette. From another note the chart ribbon icon opens a searchable picker.

## Install in a copied vault

Copy the folder containing `manifest.json`, `main.js` and `styles.css` to `.obsidian/plugins/descriptionary/`. Restart Obsidian and enable **Descriptionary** under **Settings → Community plugins**. No build, Python, keys or network connection required.

## Reading the charts

- **Heat map** displays the existing `Search/<term> word matrix.svg`. Use **Full study & passages** for that snapshot's counts, definitions and source windows. When names collide, only the unique entry in the original Spiritual Terms - Predicate Review 2026-12-16 folder receives the snapshot.
- **Frequency** ranks up to twelve words in the selected source's readings. **Bubbles** uses the same counts with area proportional to frequency. These charts update when you refresh or select a term. They can differ from the saved matrix, which can include other notes.
- **Meanings & readings** groups plain text by source heading, including proposals and challenges. Open the source for rich formatting and links. Counts include repeated wording, with common words, title words, metadata and selected administrative lines filtered out. They describe usage, not theological authority.

The picker discovers Markdown basenames beginning with `ST · ` across folders. It does not create or refresh the saved study files. The plugin is independent of Definition Atlas and Visual Explainer.

## Check

Run `node plugins/descriptionary/test.cjs` from the repository root. In a copied vault, verify switching between Grace, Faith and Faith (gift), launching from a context note, opening the source in another tab and selecting a term without a snapshot.
