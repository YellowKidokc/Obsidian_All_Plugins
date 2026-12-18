# Note Definitions integration

Based on [master at 96ec465](https://github.com/YellowKidokc/obsidian-note-definitions/tree/96ec465315d95f4c03e1927826fd6e89af824233) by Dominic Let. Original MIT license retained. Run npm ci --ignore-scripts, npm run build and npm test -- --runInBand here.

Use this bundled version with Atlas. Atomic Term/Definition notes with an ID use label as the term, aliases and language lemmas as alternate spellings, and plain_meaning or definition for preview. The dictionary updater defers edits on Atlas objects to the source note. Reading view leaves explicit Atlas definition links alone. Ordinary dictionary files retain their upstream behavior.
