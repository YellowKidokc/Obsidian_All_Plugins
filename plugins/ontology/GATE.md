# From proposals to a reviewed framework

The [ontology specification](https://github.com/YellowKidokc/Obsidian_All_Plugins/blob/04b397b6d3d545f30838a466e501e4f8d3bcc883/docs/MIND_MAP_ONTOLOGY.md) separates object identity, domains, roles, dated status and relationships. [The machine-readable schema](reader/ontology.schema.json) describes the YAML frontmatter. Each private projection is a generated view of selected records. Keep the manuscripts, run files and decisions as the sources of record.

## Try the example

Extract the example folder into a **private test vault** with Ontology enabled. Open Promotion queue in Reading view and click Open queue. Follow an object link, click Open trace, then Show API proposals. The example contains synthetic proposals only. An empty framework before review is intentional. Open Health to compare the two layers and Run outcomes to see counts. Nothing in this example is an actual crew vote or ruling.

## Build pages offline

Run from the unpacked ontology source folder. The full run must have been applied to each selected manuscript. Pass one or more paper paths, or the private HTML archives. Include the full set every time for vault-wide reports.

```sh
python -m pip install -r reader/requirements.txt
python reader/ontology.py review Paper.md Other.md -o review.json
python reader/ontology.py vault Paper.md Other.md -o "Ontology Records/Trace"
python reader/ontology.py refresh Paper.md Other.md --approvals decisions.json -o "Ontology Records/Trace"
```

Use absolute paths to put the output folder inside your vault. Keep one active projection per vault to avoid ambiguous wikilinks. The commands never send requests. The first build needs a fresh directory. Refresh checks the old pages before replacement, refuses edited files and moves retired generated pages into a hidden archive. Open traces refresh after Obsidian sees the rebuilt index. Rebuild explicitly after adding papers, changing links or recording rulings. There is no startup scan, scheduled compiler or automatic promotion. A trace reads its projection only when opened with the button. Keep projections private. Obsidian source, file search and Properties can expose proposals even when the trace hides them.

## Properties

- **O-** files hold a single object. A finding such as disputed or derived has a date and is independent of the review layer. The revision binds the reviewed content including its sources. Keep prior review exports for status history.
- **U-** files describe specific uses, including the object link, role, source quotation and run. One object can be a premise in one use and a conclusion in another. These uses are included in the object's review.
- **L-** files carry individual relationship IDs, endpoints, operation, justification, source, date, crossing and flags. A source needs a stated interpretation to support a claim. Independent confirmation needs an independence explanation. The gate blocks flagged links. A link also needs both endpoints in the framework.
- Framework relationships use properties such as `depends_on: ["[[O-C03]]"]`. Proposed links use `api_depends_on` so an ordinary query for accepted premises cannot silently include proposals. The complete edge notes preserve distinct reasons for the same pair of objects. Their IDs appear in `link_records`.
- Each generated page is checked against the projection manifest. Editing a layer in YAML cannot authorize public export. Reconcile conflicting descriptions of a reused ID before combining papers.

## Record a decision

The review file is a dictionary keyed by exact revision. Keep a separate decisions JSON file under crew-controlled filesystem permissions. Start with an empty JSON object. Copy the chosen revision hash as a key. Replace the placeholder values below with actual attestations only after review.

```json
{
  "<revision from review.json>": {
    "votes": [
      {"reviewer":"<first reviewer>","independent":true,"review":"<assessment>","vote":"accept"},
      {"reviewer":"<second reviewer>","independent":true,"review":"<assessment>","vote":"accept"}
    ],
    "promoted_by":"<responsible person>",
    "promoted_date":"<YYYY-MM-DD>"
  }
}
```

The implementation assumes a minimum of two distinct independent reviewers. Record all crew votes. For a split only, add a ruling object with fields `by` set to David, `decision` set to accept or reject, and a nonempty `reason`. Unanimous acceptance requires no ruling. Only an explicit promotion with a name and date advances a reviewed record. Keep rejected or unresolved items outside the framework. The queue excludes completed rejections. A changed endpoint also invalidates the associated link decisions.

These are local attestations. The compiler cannot authenticate people, verify crew membership or guarantee independent judgment. Protect the decisions file from model writes and unauthorized edits. Snapshot checks detect accidental changes and do not authenticate a signer.

For a public edition, add `publish_by` to each separately cleared entry, then run the README's public command. The publisher's name and selected evidence quotations will be public. Review the edition copy separately. Publish only the generated public HTML.

## Reading the reports

Backward and forward follow requirements, derivations and presuppositions. Evidence does not become a necessary dependency automatically. Root reachability looks for a declared order-zero object. The weak-link report starts with two direct dependents and fewer than two distinct supporting objects. Possible undeclared conflicts use a limited wording check for negation, so they require manual examination. The queue counts distinct adjacent framework objects and downstream dependents. Run outcomes count reviewed objects and links by contributing run within the selected records. They do not prove an edit reached a manuscript.
