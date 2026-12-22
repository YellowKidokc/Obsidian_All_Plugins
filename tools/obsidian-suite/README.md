# Obsidian Suite  |  Quick setup

Windows desktop · Python 3.10+ with Tk (standard python.org installer, including the Python launcher) · an existing Obsidian vault. No Node, pip or Git setup is needed for the packaged ZIP. Note Definitions requires Obsidian 1.13.6 or later.

1. Extract the whole folder to a short local path, for example `C:\ObsidianSuite`. Keep the tools outside the vault. Close Obsidian.
2. Double-click **START.bat** → **Set up**. Choose the vault folder containing `.obsidian`. Check the proposal before approving. The installer copies all 13 plugins, saves replaced files under `.obsidian/suite-backups`, and preserves plugin settings and the existing enabled list. It will not create a vault.
3. Reopen Obsidian → Settings → Community plugins. Enable **Semantic AI**, **Paper API**, **Ontology**, **Concept Maps** and **Semantic AI — Series Workspace**. Add **Series API** and **Typed Links** as needed. The launcher does no startup scanning or model calls.
4. Set the Windows user environment variable `DEEPSEEK_API_KEY` and restart Obsidian, or enter a key in the two API settings. Keys entered in settings are local plaintext. Keep those files out of sync and source control. Set the model ID if your account uses a different name from `deepseek-chat`.

## One right-click menu

Check the provider settings in each AI tool. Right-click a paper in the file explorer or inside the editor and choose **Semantic AI → Run ALL**, or search for **Semantic AI** in the command palette. The tools save proposals in sequence, reuse verified results when possible, and report failures and skips together. Grey items need an updated, enabled plugin. Right-click a folder to review the note count and token estimate before starting. The progress panel shows the current paper, tool and step. Click Hide to minimize it, then click the status bar or choose Show progress to reopen it. Choose Stop after this tool to end the queue safely. Series Workspace saves a local review draft. For eight additional DeepSeek tasks across the whole series, enable **Series API** and turn on **Include Series API after Run ALL** in **Semantic AI** settings.

The launcher uses missing-only mode for Paper and Series API. Paper API’s own Run all command still requests a full rerun. Ontology checks its saved record. Concept Maps looks for a matching receipt in its own tag block. A note with only older tags may need one fresh classification. Folder runs include subfolders and exclude generated 02_API, _SERIES, Ontology Records and Framework directories.

## Annotated paper

Enable **Typed Links** to include an offline annotated copy after the four note tools. To rebuild only the copy, open a paper, open the command palette and choose **Typed Links → Build tagged Markdown, private HTML and annotated copy offline**. Look in the paper folder under **02_API → Reading Copies**. The copy includes a classification index, current reports, attached Ontology findings and copyable Markdown tags and footnotes. It is private research material. Only unique literal label matches are placed on article lines. If you edit the copy, a later rebuild saves a separate version.

Open **Tagged.md** in Reading view for clean prose or **Tagged.private.html** in a browser for the local web edition. Run ALL includes these copies when Typed Links is enabled. You can also rebuild them from the original manuscript with the offline command above. Keep the entire Reading Copies folder out of public exports. The embedded proposals are readable by anyone with the file. Publish through the reviewed Framework workflow only.

Each empty `span[data-sem]` precedes a matched word. Multiple references can share one position. A lexical match identifies spelling only, so check the intended sense. Exact quotes must be unique in the paper or their recorded paragraph. Unplaced proposals stay in the index. Source mode exposes the markers. For Python, decode the Markdown comment named `semantic-layer-v1` with base64 then zlib and read JSON, or read the HTML JSON element with the same ID. Look up each span in `anchors`, then each reference by zero-based index in `records`. Start and exclusive end count Unicode characters in the original article after removing front matter and plugin blocks and normalizing newlines to LF. The HTML edition uses CommonMark with tables. Obsidian embeds, raw HTML and external images are left inactive.


## File Actions

Open **File Actions.bat** directly or choose **File Actions** from START. This works without a vault or plugin installation. Drag a folder onto any action launcher under `tools/file-actions` to prefill its input. Leave the output blank for results beside the input. Review the [File Actions guide](tools/file-actions/README.md) before moving files.

## Everyday buttons

| Action | What happens |
|---|---|
| Paper API → Run all | Sends the open manuscript to DeepSeek for 16 slots. API_01 runs first, API_07 uses ORBITS, API_15 runs several inventory, merge, link and review calls. API_16 uses the three levels and ten processes. |
| Series API → Run all | Sends all eligible manuscripts in the series plus available current suite maps and process records to DeepSeek for eight series slots. |
| Fill missing | Uses matching completed records for the same source, model and method. Run all intentionally creates a new paid run. Each plugin also has individual slot commands and Stop. A request already submitted may still be billed. |
| Series API → Search word matrix offline | Searches the latest completed SAPI_08 in the selected series. Filter before ranking and inspect the matched fields. |
| Typed Links → Refresh all traces and reports offline | One click on the circular arrow rebuilds all generated notes and reports. No API key, AI request or background watcher. |
| Typed Links → Inspect | Opens a side panel. Switch from public to research to see proposed and rejected records. |
| Typed Links → Publish cleared framework to local Markdown | Writes a versioned local edition of cleared objects and links. Never uploads or deletes anything. |

For paper 2, open the actual `02_NAME/01_GI.02.NAME.md` and press the Paper API ribbon. Save edits before running. A paper run reads that exact file. A series expects at least two numbered sibling folders, each with one unambiguous `01_*.md` story manuscript. Formal and plain variants are excluded from Series. Set the series root relative to the vault if necessary. Only run it when you intend to share this material with the provider. The full series must fit the selected model's context. No automatic trimming, retries or silent continuation after a failed slot. Use Fill missing after correcting problems.

Paper outputs live in each paper's `02_API`. Series outputs live under `_SERIES/30_API_RUNS`. Every completed slot has a receipt. Machine data and citations are proposals. Missing URLs and DOIs are flagged, not independently verified. API_15 also produces CLASSIFICATION_GRAPH.html. Earlier media-index runs have no suite receipt and are ignored. API_16 and SAPI_08 use the agreed lists and scores from 8713caa. Extra prompt wording is editable. Series identity and crosslink suggestions remain research outputs and do not silently change the graph.

## Review and release

Refresh reads applied Ontology annotations and the most recent suite API_15 map for each paper in the vault. It checks exact quotes and uses the typed-link bridge. A stale source or held bridge item stops the rebuild for inspection. It does not treat free-form reports as accepted links. Private results stay in `Ontology Records/Trace`. Open Health, Promotion queue or Run outcomes in Reading view. Run the refresh again after reviews or new maps. Do not hand-edit generated traces.

Use the latest `Ontology Records/Review-*.json` to identify exact revisions. Write independent review decisions into `Ontology Records/decisions.json` following **GATE.md**. Keep this file under trusted crew control. Refresh projects reviewed decisions. A separate `publish_by` is required for local release. The plugin supplies no authentication or vote collection service. Release writes **Markdown only** into `Framework/Edition-…`. It includes the accepted records and links cleared for release, not the original full paper. Check the edition before sharing. Do not publish the private vault. Preserve the source records so later changes can be audited.

## Included plugins

The five tools above are independent. Concept Maps is the bundled display name for Semantic AI. Its original ID, data directory, concept registry, correlations and diagram tools remain available. Ontology retains its own optional classification workflow. For the complete DeepSeek suite use the separate Paper and Series commands.

Optional plugins include Concept Dashboard, Dashboard Navigator, Definition Atlas, Note Definitions, Auto Link Title, Second Brain Black Hole and Semantic AI — Series Workspace. Note Definitions is the Atlas-integrated variant of YellowKidokc/obsidian-note-definitions at 96ec465. Series Workspace is the earlier preview workspace, distinct from Series API. Other plugins have their own startup behavior.

## Desktop tools

Each desktop tool has its own BAT launcher and short guide in `Guides`. Reports and registry data stay in `%LOCALAPPDATA%\ObsidianSuite`. CLI diagnostics require a running, focused Obsidian with the official CLI enabled in Settings → General. Doctor still works offline if the CLI is unavailable. Use a test copy first. No tool initializes Witness.
