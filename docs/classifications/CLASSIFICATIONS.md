@sig who=claude-opus55 date=2026-12-21 role=drafted-with

# Classifications — every closed vocabulary in one place

Linked from everywhere, owned here. Edit `build.py`, run it, and both this page and `classifications.json` (what the website and plugins read) update together. Unknown stays null.

## `truth_order`
Which kind of truth a claim belongs to

| value | meaning |
|---|---|
| `0` | God (ground) |
| `1` | Formal (logic, mathematics) |
| `2` | Empirical |
| `3` | Historical |
| `4` | Personal |

## `ontology_question`
The four primitive questions

| value | meaning |
|---|---|
| `existence` | is there something (state) |
| `distinction` | is it different from something else (difference) |
| `relation` | how does it bear on another (interaction) |
| `orientation` | which way is it going (direction of change) |

## `ontology_structure`
The three added structures

| value | meaning |
|---|---|
| `boundary` | partition / what is inside vs outside |
| `target` | reference state it is measured against |
| `regime` | a change in which rules apply |

## `operation`
How a claim was reached

| value | meaning |
|---|---|
| `derivation` | follows from premises |
| `investigation` | found by looking |
| `convergence` | independent lines meet |
| `inversion` | what would have to be true for this to be false |
| `uniqueness` | no rival explains it as well |

## `warrant`
How strong the support is

| value | meaning |
|---|---|
| `proved` | machine-checked or exhaustive |
| `cond` | proved if a named premise holds |
| `adm` | admitted (axiom) |
| `unv` | unverified |
| `disp` | disputed |
| `fail` | failed |

## `status_label`
Never blur these; packaging never upgrades them

| value | meaning |
|---|---|
| `present` | in the package (says nothing about truth) |
| `checked` | machine-checked (true inside the model) |
| `reviewed` | independently reviewed |
| `ruled` | David has ruled |

## `layer`
API proposal vs framework

| value | meaning |
|---|---|
| `api` | machine proposal, research only |
| `framework` | promoted by review |

## `review_status`
Review state of a record

| value | meaning |
|---|---|
| `unreviewed` |  |
| `approved` |  |
| `rejected` | kept with reason |

## `visibility`
Who may see it (enforced server-side)

| value | meaning |
|---|---|
| `research` | private |
| `public` | published |

## `page_status`
Publication state

| value | meaning |
|---|---|
| `draft` |  |
| `candidate` |  |
| `approved` |  |
| `superseded` |  |

## `metadata_review`
Who wrote the metadata

| value | meaning |
|---|---|
| `ai_candidate` | AI-proposed |
| `reviewed` | human/crew reviewed |

## `radius`
Blast radius of a flag

| value | meaning |
|---|---|
| `INERT` | nothing rests on it |
| `LOCAL` | fix it, nothing downstream moves |
| `STRUCTURAL` | named things above fall |

## `review_effect`
API review column

| value | meaning |
|---|---|
| `S` | strengthens |
| `W` | weakens |
| `R` | retract |

## `clash_type`
Kind of disagreement

| value | meaning |
|---|---|
| `factual` |  |
| `formal` |  |
| `interpretive` |  |
| `bridge` | a math-to-theology carry |
| `grounding` | the root itself |

## `verdict`
Bounded outcome of a clash

| value | meaning |
|---|---|
| `unified` |  |
| `locally_revised` |  |
| `bridge_failed` |  |
| `undecided` |  |

## `ruling_decision`
David's ruling in RULINGS.jsonl (human-owned, append-only)

| value | meaning |
|---|---|
| `ACCEPT` | stands as written |
| `REVISE` | change wording/scope |
| `REJECT` | remove; keep record |
| `SPLIT` | becomes two claims |
| `HOLD` | undecided; dependents stay frozen |

## `freshness`
Is an output still valid for the current inputs

| value | meaning |
|---|---|
| `CURRENT` | source hash + upstream runs + rulings all match |
| `STALE` | an input or ruling changed; rerun before approved output |

## `obstruction`
Why a link fails

| value | meaning |
|---|---|
| `missing_bridge` |  |
| `type_mismatch` |  |
| `definitional_conflict` |  |
| `scale_mismatch` |  |
| `known_countermodel` |  |

## `obstruction_severity`


| value | meaning |
|---|---|
| `FATAL` |  |
| `OPEN` |  |
| `RESOLVED` |  |

## `system_part`
Role of a thing inside a system

| value | meaning |
|---|---|
| `initial_condition` |  |
| `agent` |  |
| `state` |  |
| `boundary` |  |
| `operator` |  |
| `rule` |  |
| `conservation_law` |  |
| `observable` |  |

## `link_type`
Typed links between framework objects

| value | meaning |
|---|---|
| `supports` |  |
| `illustrates` | example, not a premise |
| `contradicts` |  |
| `derives_from` |  |
| `instance_of` |  |
| `fulfills` | completes what the other pointed to |

## `witness_link_type`
Links from a paper to an outside theory (Witness vault); never promote

| value | meaning |
|---|---|
| `compared_with` |  |
| `extends` |  |
| `conflicts_with` |  |
| `witnessed_by` |  |

## `process_level`
API_16 levels

| value | meaning |
|---|---|
| `1` | state: the condition changes |
| `2` | process: the rules of change change |
| `3` | architecture: what is possible changes |

## `process`
API_16 candidate processes (open list, mark new_process)

| value | meaning |
|---|---|
| `generation` | brings into existence |
| `differentiation` | produces distinguishable states |
| `transmission` | carries between locations/agents |
| `reception` | whether an input is received |
| `amplification` | increases through interaction |
| `degradation` | reduces integrity |
| `recording` | retains information about an event |
| `transfer` | changes who bears a quantity/obligation |
| `feedback` | past outcomes shape later behavior |
| `emergence` | collective properties from interaction |

## `word_matrix`
SAPI_08 fields per page/image/paper

| value | meaning |
|---|---|
| `descriptors` | ~20 broad one-word discovery terms |
| `strong_tags` | ~5 tags/phrases, each with weight 0-1 |
| `essence` | one sentence, the central meaning (editorial, not canon) |

## `search_weight`
Base scores for ranking

| value | meaning |
|---|---|
| `exact_strong_phrase` | 100 |
| `strong_tag` | 75 x weight x match quality |
| `title` | 50 |
| `essence` | 35 |
| `descriptor` | 12 |
| `alt` | 10 |
| `filename` | 2 |

## `page_payload_key`
The 24-key page contract (payload inside the R2 envelope)

| value | meaning |
|---|---|
| `shell_contract` |  |
| `page` |  |
| `seo` |  |
| `breadcrumbs` |  |
| `domains` |  |
| `reader_layers` |  |
| `verification` |  |
| `terms` |  |
| `claims` |  |
| `proofs` |  |
| `mtl` |  |
| `glyphs` |  |
| `mindmap` |  |
| `paperGrade` |  |
| `audio` |  |
| `video` |  |
| `sources` |  |
| `audit` |  |
| `navigation` |  |
| `stats` |  |
| `formalPaper` |  |
| `chi` |  |
| `settings` |  |

## `page_envelope_key`
Storage/versioning wrapper around the payload

| value | meaning |
|---|---|
| `schema_version` |  |
| `page_id` |  |
| `series_id` |  |
| `revision` |  |
| `status` |  |
| `visibility` |  |
| `payload` |  |

## `file_prefix`
Naming system

| value | meaning |
|---|---|
| `API_` | per-paper API call |
| `SAPI_` | series API call |
| `RD_` | research dossier |
| `YT_` | YouTube |
| `AT_` | attributed outside work |
| `SQ_` | stories & quotes |
| `FAQ_` | FAQ |
| `MAP_` | map |

## `source_field`
Every citation links out

| value | meaning |
|---|---|
| `who` |  |
| `work` |  |
| `year` |  |
| `url_or_doi` |  |
| `used_for` |  |

---
Be grateful for the discovery, humble about its origin, rigorous about its truth, and generous with its attribution.
