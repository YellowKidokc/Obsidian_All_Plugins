# File Actions

**Windows quick start** — Extract the whole folder. Double-click **File Actions.bat**. Python 3.10 or newer with Tk is the only requirement. The Windows installer from python.org includes Tk by default. Keep the app outside your working folders. A shortcut can live anywhere.

1. Choose an action on the left. Browse to the input folder, or drop one folder onto the action’s own .bat file. No scanning starts until you click Run or Preview.
2. Leave **Save results in** empty for a sibling folder. For example, choosing `D:\Papers` creates a dated run inside `D:\Papers - Results`. You can choose a different parent outside the input. Each run gets a fresh folder. Use **Open results** to see everything.
3. Files are included recursively. Type `*.md;*.txt` to limit supported actions by filename. Snapshot, note links and coverage always use the whole eligible tree.
4. For Organize, click **Preview changes**. Read **View report** or double-click a row. Select rows with Ctrl or Shift, or use Ctrl+A for all proposals. Click **Approve selected** and confirm. Blocked rows are listed in report.csv. Only the internal proposal can be approved. Editing a CSV cannot redirect a move.

## Choose a tool

| Group | Actions |
|---|---|
| Explore | Folder snapshot creates a clickable HTML tree and JSON. Inventory and Folder health make CSV lists. Compare folders checks matching paths by SHA-256. Watch changes polls every ten seconds until Stop and writes report.csv. ZIP backup creates an unencrypted content archive and runs a CRC check. |
| Explore duplicates | Find duplicates shows byte matches, normalized name hints and text overlap using the first 20,000 characters of up to 200 text files no larger than 2 MiB. Similarity is advisory. |
| Obsidian | Note links checks wiki links and simple frontmatter IDs. Tag index reads inline hashtags. Both use text patterns and skip Markdown files above 8 MiB. Review ambiguous links in Obsidian. API coverage counts receipt filenames in existing 02_API and 30_API_RUNS folders. It cannot establish freshness, acceptance or missing entire run folders. |
| Organize in place | Series rename proposes domain, type, words, modification date and status using editable rename_rules.json. Custom rename replaces literal text in the stem or adds a prefix when Find is blank. Extensions stay intact. |
| Organize into the run’s Files folder | Sort by topic uses local keyword suggestions. Sort by type groups extensions. Flatten folders joins subfolders with __. Move matching preserves the folder structure. Set copies aside retains one identical file, favoring non-archive paths, shallower locations and newer dates. It rechecks the keeper before relocating another copy. |

## Before you approve

Close Obsidian and pause sync while moving files. Renaming or relocating a note can break links. This tool does not rewrite references. Test on a copy first. Keep a separate full backup. Content scans skip links, reparse points, .env-prefixed entries, .obsidian, .git, .venv, .trash, node_modules, __pycache__, $RECYCLE.BIN and System Volume Information. ZIP backup omits these and empty folders. Keep reports and archives private, since they can contain paths or sensitive content.

Moves require a destination on the same volume. Choose a different disk for reports and ZIPs as needed. Every approved batch checks content hashes and occupied destinations before moving. A batch can stop partway if a file is locked or the disk becomes unavailable. Compare pending and done entries in journal.jsonl with the actual files before continuing. **Preview undo** reverses the most recent successful batch in this session after a new approval. Empty output folders may remain. After closing, use the journal as a manual recovery record.

All actions are local. The app installs no watcher or startup task. The folder tree lives in memory during a scan. For very large collections, scan a subfolder at a time.

## Source notes

- Obsidian_All_Plugins, apps/dashboard/tools/folder_snapshot.py supplies the shared capture and HTML renderer.
- David-OSv3 b53e13f, 03_CLASSIFY/03_RENAMING/rename_engine.py and rename_rules.yaml, files/inventory_core.py and engine/flatten_dedupe.py supply naming, flag and flatten functions. The rules were converted to JSON.
- FIS a044322, engines/fingerprint.py and auto_sort.py supply fingerprints and local classification.
- pipeline-workflows 9b44fc0, AUTOFOLDER/router_station/route.py supplies filename matching.
- The reviewed mover, health checks, manual watcher and note reports are local implementations informed by Python-WEB, Faith-through-physics-atoms, POF-Intelligence-CLI-API and Python-OBS-Python-Claude-. They need no external databases, services or machine-specific paths.
