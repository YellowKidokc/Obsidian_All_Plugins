# Rebuilding the suite
Base repository YellowKidokc/Obsidian_All_Plugins at docs/mind-map-ontology (cfde2dc). The portable package includes production bundles. For a source rebuild use Linux with Node 22+, npm and Python 3.10+. Run from the repository root.

```sh
(cd plugins/dashboard-navigator && npm ci --ignore-scripts && npm run build)
(cd plugins/second-brain-black-hole && npm ci --ignore-scripts && npm run build:plugin)
(cd plugins/semantic-ai && npm ci --ignore-scripts)
(cd plugins/semantic-series-workspace && node build.mjs)
(cd plugins/ontology && npm ci --ignore-scripts && npm run build)
python -m pip install --no-compile --target /tmp/portable-obsidian-libs jsonschema==4.17.3 PyYAML==6.0.5 attrs==26.1.0 pyrsistent==0.20.0 markdown-it-py==3.0.0 mdurl==0.1.2
python tools/obsidian-suite/build.py /tmp/Obsidian-Suite /tmp/portable-obsidian-libs
python -B tools/obsidian-suite/test_suite.py /tmp/Obsidian-Suite
python -I -S -B tools/obsidian-suite/test_layer.py /tmp/Obsidian-Suite
python -B tools/file-actions/test_actions.py
node tools/obsidian-suite/test_plugins.cjs /tmp/Obsidian-Suite
node tools/obsidian-suite/test_launcher.cjs /tmp/Obsidian-Suite
```

Choose empty directories for the libraries and build output. The builder excludes native extensions for Windows portability. The GUI requires Tk. Tests inject synthetic responses into an isolated copied fixture. No user papers, votes or keys are included. The suite's build script includes standalone components from the base repository and adds the new independent plugin manifests when packaging.
