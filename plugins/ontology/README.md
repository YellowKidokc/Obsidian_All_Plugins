# Ontology for Obsidian

This is an independent build derived from the maintained Semantic AI plugin. Its manifest ID is `ontology`. It includes its own provider code, settings, views, registry and commands. Semantic AI and Series Workspace can remain in place. No credentials or existing registries were copied.

The [proposed ontology](https://github.com/YellowKidokc/Obsidian_All_Plugins/blob/04b397b6d3d545f30838a466e501e4f8d3bcc883/docs/MIND_MAP_ONTOLOGY.md) defines the slot names and operations. The prompts here implement that proposal. They are new prompts, without the original BDG runs or any claim of measured improvement.

## Start with a test vault

1. Extract the install ZIP inside a test vault's `.obsidian/plugins/` directory. Check for `.obsidian/plugins/ontology/manifest.json` and enable Ontology in Community plugins.
2. Set the provider and model in Settings → Ontology. The selected provider will receive paper text on manual execution. Its API key stays in local plugin settings. Keep that file private. For local models, configure Ollama.
3. In Whole paper, review the first questions and declared root. Turn on only the named Paper or Series tasks you want. Each adds one request. Provide related excerpts in Series context when using Series. No automatic series-folder discovery takes place.
4. Open one paper and use **Ontology → Classify whole paper** or the workflow ribbon. Four baseline requests save the first answers verbatim, separate claims, apply four questions, then assign warrants and labels. Only the fourth sees the category menu and configured starting commitment. Existing headings and classifications in the actual prose remain visible. Use a neutral source for controlled comparisons. Quick tags and folder classification are separate, category-first tools.
5. Review the replies. **Apply tags** adds a single hidden reference to the manuscript for the whole run. Cancel leaves the manuscript unchanged. Quick tags still store their labels inline. Markdown source mode reveals comments. A hidden comment is not a privacy control.

## Storage and limits

- On enable, Ontology loads settings and registers controls. It schedules no watcher, retry, provider request, graph read or vault scan. Graph and identity files load on demand. Obsidian itself indexes Markdown in the vault.
- The full run is a fenced JSON record in `Ontology Records/<shard>/<hash>.md`. Keep this folder with the vault. Exclude it from publishing and other bulk classifiers. The run is private even if the preview is dismissed. Back up `.obsidian/plugins/ontology/concept-registry.json` with the records to preserve IDs for future classifications.
- The whole-paper command checks source, model and configuration before making requests. An unchanged completed run reopens the preview. There is one active whole-paper run per plugin instance. Avoid simultaneous runs on synchronized devices. Stop whole paper prevents subsequent calls once the current request returns. A failed or interrupted run stays locked. Review and move the indicated incomplete Markdown file out of the records directory to deliberately retry. No automatic retries or background resumption.
- A run makes 4 to 25 sequential calls. The pending word matrix never runs. Paper proposals are validated and included in the candidate graph. Series proposals remain in the research record and require human reconciliation. They cannot approve a merge. Identity currently follows normalized labels and registered aliases. Disambiguate homonyms before reuse. The registry still loads as a single file when required. Each request must fit the provider context window. Large papers are not automatically split.
- Use **Export current paper and labels to private HTML (offline)** for a standalone archive containing source text and expanded JSON. Anyone with this file can read the metadata. Source changes invalidate the reference. Reclassify after edits.

## Python and the public reader

Run from this folder. Use a new output path each time. Python 3.10+ is recommended.

```sh
python -m pip install -r reader/requirements.txt
python reader/ontology.py research Note.md -o private.html
python reader/ontology.py extract private.html -o private.json
python reader/ontology.py review Note.md -o review.json
python reader/ontology.py public Note.md --approvals approvals.json --edition edition.json -o reader.html
```

Use [the gate and YAML guide](GATE.md) to build Obsidian pages, review proposals and prepare the decisions file. A name alone cannot release a proposal. Edition JSON is entirely public and supplies `series`, `title`, `story`, `paperTitle`, `paper`, and optional `palette` (brown for God IS). Publish only the generated reader. The offline compiler relies on filesystem permissions for reviewer access. It supplies no hosted authentication service.

Reader filters traverse published relationships. Premise failure indicates affected claims for review. It does not refute them automatically. Returning-reader preferences use browser-local storage. The example uses illustrative objects and a short formal analysis.

## Build and check

```sh
npm ci
npm run build
node tests/smoke.cjs
python -m pip install playwright jsonschema
python tests/reader_test.py
```

The browser test uses Chromium at /usr/bin/chromium. Tests use mocked Obsidian APIs and simulated provider replies. No live vault, provider billing, sync or deployment is involved.
