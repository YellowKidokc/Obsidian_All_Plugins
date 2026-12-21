"""One source for every closed vocabulary. Edit VOCAB here, run this, and it
writes classifications.json (for the website/plugins) and CLASSIFICATIONS.md (for people)."""
import json, pathlib
HERE = pathlib.Path(__file__).parent
VOCAB = {
 "meta": {"version": "0.1", "date": "2026-12-21", "rule": "Closed lists. Add a value here first, then use it. Unknown stays null, never guessed."},
 "truth_order": {"desc": "Which kind of truth a claim belongs to", "values": {
   "0": "God (ground)", "1": "Formal (logic, mathematics)", "2": "Empirical", "3": "Historical", "4": "Personal"}},
 "ontology_question": {"desc": "The four primitive questions", "values": {
   "existence": "is there something (state)", "distinction": "is it different from something else (difference)",
   "relation": "how does it bear on another (interaction)", "orientation": "which way is it going (direction of change)"}},
 "ontology_structure": {"desc": "The three added structures", "values": {
   "boundary": "partition / what is inside vs outside", "target": "reference state it is measured against", "regime": "a change in which rules apply"}},
 "operation": {"desc": "How a claim was reached", "values": {
   "derivation": "follows from premises", "investigation": "found by looking", "convergence": "independent lines meet",
   "inversion": "what would have to be true for this to be false", "uniqueness": "no rival explains it as well"}},
 "warrant": {"desc": "How strong the support is", "values": {
   "proved": "machine-checked or exhaustive", "cond": "proved if a named premise holds", "adm": "admitted (axiom)",
   "unv": "unverified", "disp": "disputed", "fail": "failed"}},
 "status_label": {"desc": "Never blur these; packaging never upgrades them", "values": {
   "present": "in the package (says nothing about truth)", "checked": "machine-checked (true inside the model)",
   "reviewed": "independently reviewed", "ruled": "David has ruled"}},
 "layer": {"desc": "API proposal vs framework", "values": {"api": "machine proposal, research only", "framework": "promoted by review"}},
 "review_status": {"desc": "Review state of a record", "values": {"unreviewed": "", "approved": "", "rejected": "kept with reason"}},
 "visibility": {"desc": "Who may see it (enforced server-side)", "values": {"research": "private", "public": "published"}},
 "page_status": {"desc": "Publication state", "values": {"draft": "", "candidate": "", "approved": "", "superseded": ""}},
 "metadata_review": {"desc": "Who wrote the metadata", "values": {"ai_candidate": "AI-proposed", "reviewed": "human/crew reviewed"}},
 "radius": {"desc": "Blast radius of a flag", "values": {
   "INERT": "nothing rests on it", "LOCAL": "fix it, nothing downstream moves", "STRUCTURAL": "named things above fall"}},
 "review_effect": {"desc": "API review column", "values": {"S": "strengthens", "W": "weakens", "R": "retract"}},
 "clash_type": {"desc": "Kind of disagreement", "values": {
   "factual": "", "formal": "", "interpretive": "", "bridge": "a math-to-theology carry", "grounding": "the root itself"}},
 "verdict": {"desc": "Bounded outcome of a clash", "values": {
   "unified": "", "locally_revised": "", "bridge_failed": "", "undecided": ""}},
 "ruling_decision": {"desc": "David's ruling in RULINGS.jsonl (human-owned, append-only)", "values": {
   "ACCEPT": "stands as written", "REVISE": "change wording/scope", "REJECT": "remove; keep record", "SPLIT": "becomes two claims", "HOLD": "undecided; dependents stay frozen"}},
 "freshness": {"desc": "Is an output still valid for the current inputs", "values": {
   "CURRENT": "source hash + upstream runs + rulings all match", "STALE": "an input or ruling changed; rerun before approved output"}},
 "obstruction": {"desc": "Why a link fails", "values": {
   "missing_bridge": "", "type_mismatch": "", "definitional_conflict": "", "scale_mismatch": "", "known_countermodel": ""}},
 "obstruction_severity": {"desc": "", "values": {"FATAL": "", "OPEN": "", "RESOLVED": ""}},
 "system_part": {"desc": "Role of a thing inside a system", "values": {
   "initial_condition": "", "agent": "", "state": "", "boundary": "", "operator": "", "rule": "",
   "conservation_law": "", "observable": ""}},
 "link_type": {"desc": "Typed links between framework objects", "values": {
   "supports": "", "illustrates": "example, not a premise", "contradicts": "", "derives_from": "",
   "instance_of": "", "fulfills": "completes what the other pointed to"}},
 "witness_link_type": {"desc": "Links from a paper to an outside theory (Witness vault); never promote", "values": {
   "compared_with": "", "extends": "", "conflicts_with": "", "witnessed_by": ""}},
 "process_level": {"desc": "API_16 levels", "values": {
   "1": "state: the condition changes", "2": "process: the rules of change change", "3": "architecture: what is possible changes"}},
 "process": {"desc": "API_16 candidate processes (open list, mark new_process)", "values": {
   "generation": "brings into existence", "differentiation": "produces distinguishable states",
   "transmission": "carries between locations/agents", "reception": "whether an input is received",
   "amplification": "increases through interaction", "degradation": "reduces integrity",
   "recording": "retains information about an event", "transfer": "changes who bears a quantity/obligation",
   "feedback": "past outcomes shape later behavior", "emergence": "collective properties from interaction"}},
 "word_matrix": {"desc": "SAPI_08 fields per page/image/paper", "values": {
   "descriptors": "~20 broad one-word discovery terms", "strong_tags": "~5 tags/phrases, each with weight 0-1",
   "essence": "one sentence, the central meaning (editorial, not canon)"}},
 "search_weight": {"desc": "Base scores for ranking", "values": {
   "exact_strong_phrase": 100, "strong_tag": "75 x weight x match quality", "title": 50, "essence": 35,
   "descriptor": 12, "alt": 10, "filename": 2}},
 "page_payload_key": {"desc": "The 24-key page contract (payload inside the R2 envelope)", "values": {k: "" for k in [
   "shell_contract","page","seo","breadcrumbs","domains","reader_layers","verification","terms","claims","proofs",
   "mtl","glyphs","mindmap","paperGrade","audio","video","sources","audit","navigation","stats","formalPaper","chi","settings"]}},
 "page_envelope_key": {"desc": "Storage/versioning wrapper around the payload", "values": {k: "" for k in [
   "schema_version","page_id","series_id","revision","status","visibility","payload"]}},
 "file_prefix": {"desc": "Naming system", "values": {
   "API_": "per-paper API call", "SAPI_": "series API call", "RD_": "research dossier", "YT_": "YouTube",
   "AT_": "attributed outside work", "SQ_": "stories & quotes", "FAQ_": "FAQ", "MAP_": "map"}},
 "source_field": {"desc": "Every citation links out", "values": {k: "" for k in ["who","work","year","url_or_doi","used_for"]}},
}
(HERE/"classifications.json").write_text(json.dumps(VOCAB, indent=2, ensure_ascii=False), encoding="utf-8")
md = ["@sig who=claude-opus55 date=2026-12-21 role=drafted-with", "",
      "# Classifications — every closed vocabulary in one place", "",
      "Linked from everywhere, owned here. Edit `build.py`, run it, and both this page and `classifications.json` (what the website and plugins read) update together. Unknown stays null.", ""]
for k, v in VOCAB.items():
    if k == "meta": continue
    md += [f"## `{k}`", v.get("desc",""), "", "| value | meaning |", "|---|---|"]
    md += [f"| `{a}` | {b} |" for a, b in v["values"].items()] + [""]
md += ["---", "Be grateful for the discovery, humble about its origin, rigorous about its truth, and generous with its attribution."]
(HERE/"CLASSIFICATIONS.md").write_text("\n".join(md)+"\n", encoding="utf-8")
print("vocabularies:", len(VOCAB)-1)
