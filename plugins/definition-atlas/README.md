# Definition Atlas 0.2.0

Extract the `definition-atlas` folder containing main.js, manifest.json and styles.css into a copied vault's `.obsidian/plugins/`. Reload Obsidian, enable Definition Atlas in Community plugins and open the book icon. The other plugins can stay installed. No API key is needed for local features.

## Create an object

Choose **Browse categories / New object**. Search the 15 named categories or choose **+ Add category**. Enter guidance and optional comma-separated lowercase field names such as `root, stem`. Custom templates are stored in this plugin's local data.json. Select the category, enter a label and an already assigned registry ID and create the draft. Term notes use the definitions folder and def-type atomic. Other notes start at the vault root. Add explicit tags for Concept Dashboard. The plugin checks cached IDs and never assigns registry identities. The guidance is proposed, not an authoritative taxonomy.

Edit the Markdown frontmatter in source mode. For example, these properties can be used in a Term/Definition note with an assigned ID.

```yaml
label: Love
aliases: [charity, gift]
context_needed: [gift]
greek: { lemma: ἀγάπη, strongs: G26, translit: agape, gloss: love }
hebrew: { lemma: null, strongs: null, translit: null, gloss: null }
lxx_bridge:
supports: ["[[Another note]]"]
orbits:
mo_layer:
record_type:
```

Use **Add classification** to append scheme/value pairs to the classifications property. Obsidian may reformat YAML when writing properties. Use quoted wikilinks for supports, contradicts, derives_from and instance_of. The sidebar graph is a local outgoing tree with four filters. External destinations are read from inline Markdown and source properties. In Reading view, use **[[def:charity]]** to see the plain meaning on hover and open the linked record. Exact labels take precedence among definitions. Ambiguous matches stay unresolved. The core graph and Live Preview are unchanged.

## Read everything on a term

Open the paper you want as context, choose **Read everything on…**, then select an object. Paper means the active file. Series uses series or the registry prefix. Scripture selects notes with book, type Scripture or a Scripture/ path. For the 66-book ordering use full English book names, chapter and verse. Chronological uses date, created or file creation time. Series order uses position or the registry number. Role uses role or type.

Scanning reads Markdown bodies including code and excludes the root _refs folder. Matches in one sentence or paragraph share an excerpt and the first matching line. Sentence windows stop at paragraph boundaries. The reading note uses the sanitized label. Keep personal text outside the refs markers and preserve the owner comment. Conflicting names or damaged markers stop regeneration.

## Optional API review

Review the displayed payload before sending it. A one-use key authorizes one DeepSeek request. The theme option sends excerpts and accepts only a list of group names. Review the proposed groups before generating the note. No branch applies edits or grants canon status.

Receipts live under `.APICALLS/25_ROT/receipts/`. The shared ledger header used here is `run_id,date,object_id,branch,tag,result,receipt,used`. An incompatible existing header blocks the call. New suggestions start with N. Manually set used to Y in the CSV after using a suggestion. Protect receipts and ledger as vault data. Failed or interrupted runs may have only a receipt.

## Development

From this folder run the following with Node 24. The build bundles Semantic Shared transport and Series Workspace hashing. The smoke test uses jsdom with a fake Obsidian API, in-memory vault and mocked provider.

```sh
(cd ../semantic-ai && npm ci)
sh build.sh
node --test test.cjs
deps=$(mktemp -d)
npm install --prefix "$deps" jsdom@29
NODE_PATH="$deps/node_modules" node smoke.cjs
```

## 0.3.0 · FIS integration

The native catalog adds Reviewer State, Convergence (CON) and Series. Run node build.cjs with the sibling semantic-ai esbuild dependencies installed. The build normalizes Markdown line endings for the prompt catalog.

Start the companion FIS Dashboard at http://127.0.0.1:3000 on your computer. Use Research notes with DeepSeek or Open Series Atlas from the command palette. These desktop views use the local dashboard in a webview. Native commands remain independent. Browser and Obsidian webview storage may be separate. Transfer series and convergence records with their export and import buttons.

Select a folder explicitly to search its Markdown. The dashboard skips dot paths, _refs and _Dashboards, files over 16 MiB and unreadable metadata. Public queries go to Wikipedia or Crossref. Research drafts require a preview and one approved paid DeepSeek request. Keep DEEPSEEK_API_KEY in the environment of the dashboard process. The native plugin's earlier DeepSeek commands have separate settings. Verify all citations before copying a proposal into your notes.
