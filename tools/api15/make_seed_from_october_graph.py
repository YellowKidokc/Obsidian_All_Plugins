"""Builds seed_god_as_root.json from the hand-made Classification Graph (Oct 25, 2026),
converted to the API_15 graph shape (typed edges, layer). Run once; the output is the
test data for render_graph.py."""
import json
from pathlib import Path

def n(id, t, tier, part, role, reg, w, deps, claim, rcpt, scope="—", out="—", canon="open", obs=(), layer="framework"):
    return dict(id=id, t=t, tier=tier, part=part, role=role, reg=reg, w=w, deps=list(deps), claim=claim,
                rcpt=rcpt, scope=scope, out=out, canon=canon, obs=[list(o) for o in obs], layer=layer)

M = "States and moves (in the model)"
NODES = [
 n("A0","God is",0,"initial_condition","axiom","spiritual","adm",[],"The self-existent Triune God is the ground of all created reality.","David's ruling (the one node meeting all five canon conditions)",canon="canon"),
 n("P3","Consistent reasoning holds",2,"rule","assumption","formal","adm",["A0"],"Non-contradiction and identity hold in the framework.","Presupposed by every proof"),
 n("A1.1","Existence",1,"initial_condition","corollary of A0","formal","cond",["A0"],"Something exists rather than nothing. Follows directly from God is.","Derived from A0 (October A0 rerun); its denial is also self-defeating",out="Holds"),
 n("A1.2","Distinction",1,"state","corollary of A0","formal","cond",["A0"],"What exists admits of distinction: first of all, Creator and creature.","Derived from A0 with free creation (October A0 rerun)",out="Holds"),
 n("SPIRIT","The Spirit",3,"agent","definition","spiritual","adm",["A0"],"The one who awakens; the only agent who may act on a person at phase -1.","GRACE-001 agent list (revelation)"),
 n("PERSON","The person",3,"agent","definition","spiritual","adm",["A0"],"The one who responds; the only agent who may accept or refuse.","GRACE-001 agent list"),
 n("ADV","The adversary",3,"agent","definition","spiritual","adm",["A0"],"Can keep a person's door closed; cannot open it or restore.","ThreeAgents.lean (conditional model)"),
 n("PHASE","Phase: -1, 0, +1",3,"state","definition","spiritual","adm",["A1.2"],"Away, awakened but undecided, or turned toward God.","GRACE-001 state space"),
 n("PSIGN","The bondage premise",3,"rule","named premise","spiritual","adm",["A0"],"The operations available to a fallen will preserve its orientation.","Witnesses: Jer 13:23; Augustine; Luther (1525)"),
 n("FC","Free choice",3,"agent","named premise","spiritual","adm",["PERSON"],"The person's response could truly have gone the other way.","FREE-CHOICE-001: nine checks pass at scope; freedom itself admitted"),
 n("BC6a","An outside source exists",3,"boundary","named premise","spiritual","adm",["A0"],"Restoration has a source outside every created system. (Proposed split of BC6.)","Proposal, Oct 25 rerun",obs=[("missing bridge","most of BC6's 71 dependents may need only this half","OPEN")],layer="api"),
 n("BC6b","The source never runs out",3,"boundary","named premise","spiritual","adm",["BC6a"],"The outside source's capacity is unlimited. (Proposed split of BC6.)","Witness: the Soteriological Limit theorem (any finite source is exhausted)",layer="api"),
 n("BC2","Grace external to the system",3,"boundary","theorem","spiritual","cond",["W1","PSIGN"],"A moral system closed to outside help cannot raise its own coherence.","Wall.lean + the bondage premise",scope=M,out="Holds",obs=[("type mismatch","the old thermodynamic proof: people are not closed physical systems","FATAL"),("missing bridge","the Wall route needs only the bondage premise","RESOLVED")]),
 n("W1","The Wall (orbit theorem)",4,"rule","theorem","formal","proved",["P3"],"What every internal operation preserves stays fixed; changing it needs an operation from outside.","Wall.lean: invariant_preserved, change_requires_outside_op (no custom axioms)",scope="Formal, any system",out="Holds",canon="open (4 of 5 gates; awaiting David's ruling)"),
 n("C8.1","Self-flip impossible",4,"conservation_law","theorem","spiritual","cond",["W1","PSIGN"],"No person can flip their own sign.","Wall.lean: works_cannot_flip",scope=M,out="Holds"),
 n("C8.2","Works cannot restore",4,"conservation_law","theorem","spiritual","cond",["W1","PSIGN"],"No amount of works performed from inside restores the orientation.","Wall.lean; Z3 valid from its own premises",scope=M,out="Holds"),
 n("REC","The record is never erased",4,"conservation_law","theorem","spiritual","cond",["SPIRIT","PERSON"],"Restoration preserves the person's identity and history.","Wall.restore_preserves_identity; Grace001Consent record theorems",scope=M,out="Holds"),
 n("GA","Awaken",4,"operator","definition","spiritual","adm",["SPIRIT","PHASE","BC6a"],"Moves a person from -1 to 0. Only the Spirit may do it.","GRACE-001 port A; Lean only_spirit_awakens",obs=[("definitional conflict","GPT: the phase model can assume its conclusion; labeled a theological premise","RESOLVED")]),
 n("GR","Respond",4,"operator","theorem","spiritual","cond",["GA","FC","PERSON"],"The awakened person accepts or refuses; both are real outcomes from one starting state.","Grace001Consent.both_responses_permitted",scope=M,out="Holds"),
 n("GG","Grow",4,"operator","theorem","spiritual","cond",["GR","BC6a"],"Restoring growth begins only after acceptance. (Sanctification.)","GRACE-001 port G; growth rate is a chosen placeholder",scope=M,out="Holds"),
 n("BRJ","Justification <-> reset",5,"operator","isomorphism","formal <-> spiritual","proved",["GR"],"Justification behaves exactly like a reset of standing: declared once, unchanged by repetition.","JUSTIFICATION_RESET_BRIDGE/BRIDGE_REPORT.md",scope="States and moves, on standing only",out="Holds (fails for the whole person, as expected)",obs=[("scale mismatch","full-person map fails; standing-only map passes","RESOLVED")]),
 n("BRG","Gravity <-> grace",5,"operator","isomorphism","physical <-> spiritual","fail",["GR"],"\u201cYou can resist grace. You can't resist gravity.\u201d States match; the response step has no counterpart.","GravityAndGrace.lean; Law1GeodesicAndRocket.lean",scope="States only",out="Fails as a mechanism",canon="open (kept on record)",obs=[("known countermodel","gravity has no self-step","FATAL")]),
 n("L5","The cross (Law 5)",5,"rule","theorem","spiritual","cond",["REC"],"Within these definitions, the judge who pays satisfies justice and mercy at full strength.","Law5JusticeMercy.lean: cross_maximizes_both",scope="Within stated definitions",out="Holds; uniqueness open",obs=[("missing bridge","judge-pays is a hypothesis, not yet derived (round 2)","OPEN")]),
 n("JUDGES","The Judges cycle",5,"observable","empirical hypothesis","embodied (historical)","unv",["BRJ","GG"],"Before Pentecost, renewals tied to a leader end when the leader dies (Judg 2:18-19; 2 Chr 24:17-18).","Proposed test, Oct 25",out="Not yet established",layer="api"),
 n("TEST04","Grace response time",5,"observable","empirical hypothesis","embodied (historical)","disp",["BC2"],"As preparation P(t) rises, falls become more complex.","test04_results.json (two inconsistent datasets)",out="Not yet established",obs=[("definitional conflict","P(t) is hand-assigned and rises with the date, so it measures time","OPEN")]),
 n("FRUIT","Fruit, readable over time",5,"observable","empirical hypothesis","embodied","unv",["GG"],"Growth shows up as observable fruit over time (Gal 5:22-23).","System Frame: observables",out="Not yet established",obs=[("missing bridge","no measurement protocol yet","OPEN")]),
]
DERIVED = {"theorem", "corollary of A0", "isomorphism"}
ORDER = {"spiritual": 0, "formal": 1, "embodied": 4, "embodied (historical)": 3}
edges = []
for x in NODES:
    for d in x.pop("deps"):
        edges.append({"from": x["id"], "to": d, "type": "derived_from" if x["role"] in DERIVED else "depends_on",
                      "why": "", "layer": x["layer"]})
    x["order"] = ORDER.get(x["reg"])
# a few non-structural edges the October graph implied in its notes
edges += [
    {"from": "BRG", "to": "BRJ", "type": "challenges", "why": "Same response step: works for standing (BRJ), has no counterpart in gravity (BRG).", "layer": "framework"},
    {"from": "FRUIT", "to": "GG", "type": "predicts", "why": "If growth is real, it should show as fruit over time.", "layer": "api", "crossing": "0 -> 4"},
    {"from": "JUDGES", "to": "GG", "type": "predicts", "why": "Leader-tied renewal ending at death is what growth without indwelling looks like.", "layer": "api", "crossing": "0 -> 3"},
]
out = {
    "meta": {"title": "God as Root", "subtitle": "GI.01 · classification graph · seed from the Oct 25 graph",
             "series": "GOD IS", "paper": "GI.01"},
    "nodes": NODES, "edges": edges,
}
p = Path(__file__).with_name("seed_god_as_root.json")
p.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print("wrote", p.name, len(NODES), "nodes", len(edges), "edges")
