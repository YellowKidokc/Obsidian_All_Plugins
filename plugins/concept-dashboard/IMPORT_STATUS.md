# Concept Dashboard desktop integration

Derived from [39a76f8](https://github.com/YellowKidokc/Obsidian-Tags-Data-Analytics/tree/39a76f8ca7bbfff527fb89e5a50eb1a497c635a4). Original MIT license retained. Run npm ci --ignore-scripts, npm run build and node test.cjs here.

The scanner uses Obsidian metadata for frontmatter and inline tags. Generated dashboards, the output folder and Atlas reading notes are excluded. The tag picker supports search. A batch reuses a single vault scan. Explicitly tagged Atlas terms appear as links. Existing files need a matching managed region for updates. Personal text belongs outside the markers. Back up and move older unmarked dashboard files before regenerating.

This desktop build runs Python helpers from the installed folder with isolated temporary files. Settings accept the Python executable path without flags. Basic analysis has a fallback. Optional model downloads and PostgreSQL require separate configuration. PostgreSQL sync is off by default and can transfer note content when enabled. Advanced model and database integration remain unverified.
