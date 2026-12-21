"""Review records live outside the model's write path. An identity is a trusted local attestation."""
from datetime import date
import hashlib
import json
import re

PREDICATES = set("""defines depends_on derived_from supports contradicts qualifies illustrates
presupposes corresponds_to independently_confirms predicts fulfills cites challenges
replaces revises belongs_to""".split())
OPERATIONS = {"derivation", "investigation", "convergence", "inversion", "uniqueness"}
API = dict(layer="api", promoted_by=None, promoted_date=None)


def revision(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


def day(value):
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def name(value):
    return value.strip().casefold() if isinstance(value, str) else ""


def decision(record, entry):
    """Return promotion metadata only for a completed independent review."""
    if record.get("flags") or not isinstance(entry, dict):
        return None
    votes = entry.get("votes")
    promoter = name(entry.get("promoted_by"))
    when = day(entry.get("promoted_date"))
    if not promoter or not when or not isinstance(votes, list) or len(votes) < 2:
        return None
    reviewers = set()
    positions = set()
    for vote in votes:
        if not isinstance(vote, dict):
            return None
        who = name(vote.get("reviewer"))
        if not who or who in reviewers or vote.get("independent") is not True:
            return None
        if not name(vote.get("review")) or vote.get("vote") not in ("accept", "reject"):
            return None
        reviewers.add(who)
        positions.add(vote["vote"])
    if len(positions) == 2:
        ruling = entry.get("ruling")
        if not isinstance(ruling,dict) or name(ruling.get("by")) != "david" or ruling.get("decision") != "accept" or not name(ruling.get("reason")):
            return None
    elif positions != {"accept"} or entry.get("ruling") is not None:
        return None
    return dict(layer="framework", promoted_by=entry["promoted_by"].strip(), promoted_date=when.isoformat())


def rejected(entry):
    if not isinstance(entry,dict) or not isinstance(entry.get("votes"),list):
        return False
    votes=entry["votes"]
    if len(votes)<2 or not all(isinstance(v,dict) and name(v.get("reviewer")) and
        name(v.get("review")) and v.get("independent") is True and
        v.get("vote") in ("accept","reject") for v in votes):
        return False
    if len({name(v["reviewer"]) for v in votes})!=len(votes):
        return False
    choices={v["vote"] for v in votes}
    ruling=entry.get("ruling")
    return (choices=={"reject"} and ruling is None) or (
        len(choices)==2 and isinstance(ruling,dict) and name(ruling.get("by"))=="david"
        and ruling.get("decision")=="reject" and bool(name(ruling.get("reason"))))


def evaluate(graph, ledger):
    result = {"nodes": [], "edges": []}
    versions = {}
    accepted = set()
    for group in result:
        for item in graph[group]:
            current = {**item, **API}
            if group == "edges":
                current["endpoints"] = [versions.get(item[k]) for k in ("from","to")]
            key = revision(current)
            versions[item["id"]] = key
            entry = ledger.get(key)
            promotion = decision(current, entry)
            if group == "edges" and not {item["from"],item["to"]} <= accepted:
                promotion = None
            if promotion:
                accepted.add(item["id"])
                current.update(promotion)
            current["visibility"]="public" if promotion and name(entry.get("publish_by")) else "research"
            current["review_state"] = "promoted" if promotion else ("rejected" if rejected(entry) else "pending")
            current["revision"] = key
            result[group].append(current)
    return result


def link_flags(edge, nodes):
    flags = set(edge.get("flags", []))
    if edge["predicate"] not in PREDICATES or edge["operation"] not in OPERATIONS:
        flags.add("invalid_relationship")
    if not name(edge["reason"]) or not name(edge["source"]):
        flags.add("missing_justification")
    if edge["predicate"]=="independently_confirms" and not name(edge.get("independence")):
        flags.add("missing_independence")
    if edge["predicate"]=="supports" and not name(edge.get("interpretation")):
        flags.add("missing_interpretation")
    a,b = (set(nodes[edge[k]]["orders"]) for k in ("from","to"))
    if not a or not b:
        flags.add("unknown_order")
    if a != b:
        reason = name(edge.get("crossingReason"))
        if not reason or re.fullmatch(r"[0-4, →>\-]+",reason):
            flags.add("unnamed_crossing")
        edge["crossing"] = ",".join(map(str,sorted(a))) + " -> " + ",".join(map(str,sorted(b)))
    return sorted(flags)
