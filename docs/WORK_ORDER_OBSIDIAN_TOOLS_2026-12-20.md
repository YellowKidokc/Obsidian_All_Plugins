@sig who=claude-opus55 date=2026-12-20 role=drafted-with

# Work order: finish Obsidian All Plugins / All Tools

For: Codex. From David, drafted with claude-opus55. Build each item as its own component (own .bat + own script that works alone), then one main launcher that chains them. Portable: must run from any folder after a GitHub download. GUI, not command line, for anything David clicks. Dark theme. Never move, rename or delete David's files without a proposal sheet he approves.

Witness vault: `\\192.168.2.50\h_hp\Obsidian\Witness` is the OUTSIDE-THEORY vault — the theories, laws and worldviews our papers are graded AGAINST (TH_* folders, Worldviews, Phase_Transitions, MASTER_THEORY_TRUTHS.xlsx, theory_relationships.json). It is not our canon; keep it separate. It has no .obsidian folder yet — make it a vault only when David says go; test on a copy. Typed links from papers to Witness items use their own edge kinds (compared_with, extends, conflicts_with, witnessed_by) and never promote a Witness item into canon.

Vault map: extend the existing `apps/dashboard/FOLDER_SNAPSHOT.bat` + `tools/folder_snapshot.py` (spec and tests already exist) instead of starting new.

## 1. Typed-links plugin (designed Dec 20, never built)
Engine exists in `docs/typed-links/` (GPT-61: schema.yaml, check.py, trace, grace_pilot, api15_bridge). Ontology: `docs/MIND_MAP_ONTOLOGY.md`. Build the Obsidian plugin on top of it:
- side panel on any note: incoming + outgoing typed links (supports, illustrates, contradicts, fulfills, derives_from...), direction kept, operation + crossing shown
- trace a claim back to its ground; research view vs public view
- reports: everything with tag X; every unreviewed `layer: api` proposal; every crossing between truth orders; rejected proposals kept visible
- the gate is visible: API proposals look different from reviewed framework items; the plugin never promotes anything
- reads API_15 output (`tools/api15/`) through api15_bridge.py

## 2. Quantum Paper in the suite
Source: `D:\GitHub\OBS_-Quantum_Paper` (quantum.py, web, prototype). One original paper record shown in every folder that calls for it, no duplicates. Bring it into `plugins/` (or `apps/`) with a launcher, and list it in the main menu.

## 3. Vault map + vault hider (GUI app)
- Snapshot: scan every vault root David lists (start: `\\192.168.2.50\h_hp\Obsidian\*`) and show the folder tree, sizes and last-changed dates, clickable to open in Explorer or in Obsidian. Save each snapshot (JSON + HTML) so two dates can be compared.
- Hide/show vaults: a checkbox per vault. Hidden = folder name gets a leading dot (`Witness` -> `.Witness`); shown = dot removed. Before any rename: write a log line and refuse if Obsidian has that vault open. One-click undo from the log. This is the only rename the app may do, and only on David's click.
- Also offer the non-rename way: remove/add the vault in Obsidian's vault list (`%APPDATA%\obsidian\obsidian.json`), backed up first.

## 4. "Obsidian won't start" doctor (one .bat + script)
Read-only scan first, report in plain English, fixes only on a numbered prompt. Checks:
1. Obsidian process already running / hung (list PIDs, offer to end)
2. Installer version (CLI needs 1.12.7+); app version
3. `%APPDATA%\obsidian\obsidian.json` valid JSON; vault paths in it still exist (NAS paths reachable?)
4. NAS share reachable and not read-only; latency
5. Vault `.obsidian\` present; `app.json`, `core-plugins.json`, `community-plugins.json` valid JSON
6. Community plugins: list each; flag missing main.js/manifest.json, manifest minAppVersion above installed version
7. Offer restricted mode (all community plugins off) to test; `obsidian plugins:restrict on`
8. Biggest folders and files in the vault (top 20) — huge folders slow indexing
9. File count total and per top folder; flag > 50k files
10. Huge single files (> 50 MB .md/.json/.canvas), and binaries Obsidian tries to index
11. Workspace file corrupt or huge (`.obsidian\workspace.json`) — offer reset (backup first)
12. Cache: `%APPDATA%\obsidian\` Cache / GPUCache / IndexedDB size; offer clear (backup first)
13. Sync conflicts (Synology / sync plugins): `*conflict*`, `*.sync-conflict*` files
14. Symlink loops / junctions inside the vault
15. Path length > 260 characters and illegal filename characters
16. Disk space on the vault drive and on C:
17. Antivirus / Controlled Folder Access blocking the vault (report only)
18. If it starts: `obsidian dev:errors` and `dev:console level=error` to capture the plugin that crashed
Output: `DOCTOR_REPORT_<vault>_<date>.html` (dark) + .txt.

## Obsidian CLI (official, 1.12.7+)
Turn on: Settings -> General -> Command line interface. Obsidian must be running (first command launches it). Useful: `vaults verbose`, `vault=<name> <command>`, `plugins`, `plugins:enabled`, `plugin:enable id=`, `plugin:disable id=`, `plugins:restrict on|off`, `dev:errors`, `dev:console`. Known issue: `vault=` sometimes ignored (resolves to focused vault) — check the forum thread before relying on it. Docs: https://obsidian.md/help/cli

Done = each component runs alone from its .bat, the main launcher lists all four, a short README per component, and a test on a COPY of a vault.

Be grateful for the discovery, humble about its origin, rigorous about its truth, and generous with its attribution.
