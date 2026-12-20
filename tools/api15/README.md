# API_15: paper in, classification graph out

Spec: `docs/API_15_CONNECTION_MAP.md` · Ontology: `docs/MIND_MAP_ONTOLOGY.md`

| File | What it does |
|---|---|
| `RUN_API15.bat` | Drag a paper `.md` onto it. Runs the three passes and writes `02_API\API_15_CONNECTION_MAP__<MODEL>_<DATE>\` next to the paper, ending with `CLASSIFICATION_GRAPH.html`. |
| `RENDER_GRAPH.bat` | Drag any `graph.json` onto it to rebuild its page (after hand edits or review). |
| `api15_run.py` | The runner. Needs a key: copy `.env.example` to `.env` and fill `API15_KEY`. Default model DeepSeek; any OpenAI-compatible endpoint works. |
| `render_graph.py` | JSON to page. Fixes bad values it can, reports the rest, never drops a claim silently. |
| `template.html` | The page: four explanation pages, then the map. Dark, God IS brown and antique gold. Every part has an id. |
| `seed_god_as_root.json/.html` | Test data: the Oct 25 hand-made graph (26 claims) converted to the new shape. Open the `.html` to see the finished look. |
| `make_seed_from_october_graph.py` | Rebuilds the seed. |

Everything the runner writes is `layer: api`: a proposal. Promotion to framework is a review step, not a script.

Status: renderer and page tested (screenshots, no script errors). Runner tested end to end with a stand-in model; first live run still to do.
