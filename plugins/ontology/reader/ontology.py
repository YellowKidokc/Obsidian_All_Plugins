"""Local, offline Ontology projections. No network access."""
import argparse
from gate import API, evaluate, revision, link_flags, name
import hashlib
import json
import re
from pathlib import Path

OLD_START = "%%--- ONTOLOGY TAGS ---%%"
OLD_END = "%%--- END ONTOLOGY TAGS ---%%"
START = "<!--ontology:v1 "
END = " :ontology-->"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def embedded(text):
    return json.dumps(text, ensure_ascii=False).replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")


def read(path):
    raw = path.read_bytes().decode()
    if path.suffix.lower() == ".html":
        match = re.search(r'<script type="application/json" id="ontology-v1">(.*?)</script>', raw, re.S)
        if not match:
            raise ValueError("Missing metadata")
        return json.loads(match[1])
    if OLD_START in raw:
        raw=raw.replace(OLD_START,START).replace(OLD_END,END)
    if raw.count(START) != 1 or raw.count(END) != 1:
        raise ValueError(f"Expected one Ontology block in {path}")
    before, rest = raw.split(START)
    payload, after = rest.split(END)
    body = re.sub(r'(?:\r?\n){2}$', '', before) + after
    legacy = re.sub(r'%%--- SEMANTIC TAGS ---%%.*?%%--- END SEMANTIC TAGS ---%%', '', body, flags=re.S)
    source = re.sub(r'(?:\r?\n){0,2}%%--- SEMANTIC TAGS ---%%.*?%%--- END SEMANTIC TAGS ---%%', '', body, flags=re.S)
    tags = json.loads(payload)
    expanded = []
    for tag in tags:
        pointer = tag.get("metadata", {}).get("record")
        if pointer:
            if not re.fullmatch(r"Ontology Records/[0-9a-f]{2}/[0-9a-f]{64}\.md", pointer):
                raise ValueError("Invalid sidecar")
            if tag["type"] == "OntologyRecord":
                sidecar = next((base / pointer for base in path.resolve().parents if (base / pointer).is_file()), None)
                if not sidecar:
                    raise ValueError("Missing record " + pointer)
                record = json.loads("\n".join(sidecar.read_text().splitlines()[1:-1]))
                if record["run"] != tag["uuid"]:
                    raise ValueError("Mismatched record")
                expanded.extend(record["tags"])
            else:
                raise ValueError("Unknown record type")
        else:
            expanded.append(tag)
    tags = expanded
    source_hash = digest(source)
    for tag in tags:
        meta = tag.get("metadata", {})
        if meta.get("run") and meta.get("sourceHash") not in (source_hash, digest(legacy)):
            raise ValueError(f"Stale classification in {path}. Review and reclassify.")
    return dict(body=body, tags=tags)


def research(path):
    from markdown_it import MarkdownIt
    obj = read(path)
    body = MarkdownIt("commonmark", {"html": False}).render(obj["body"])
    return ('<!doctype html><meta charset="utf-8"><title>Private research</title>'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">'
            '<style>body{max-width:44rem;margin:5% auto;font:19px/1.6 Georgia;padding:1rem}</style>'
            + body + '<script type="application/json" id="ontology-v1">' + embedded(obj) + '</script>')


def collect(paths):
    nodes, edges = {}, {}
    for path in paths:
        for tag in read(path)["tags"]:
            uid = tag["uuid"]
            m = tag.get("metadata") or {}
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}",uid):
                raise ValueError("Unsafe object ID")
            run = m.get("run")
            occurrence = dict(run=run, source=m.get("source"), source_hash=m.get("sourceHash"),
                              signature=m.get("@sig"), uses=m.get("uses",[]), status_date=m.get("statusDate",m.get("date")), answers=m.get("answers"))
            node = dict(id=uid, label=tag["label"], kind=m.get("kind", tag["type"]),
                        classes=m.get("classes", [tag["type"]]), domains=m.get("classes",[tag["type"]]), topics=tag.get("topics",[]),
                        finding=m.get("status","open"), orders=m.get("orders", []),
                        plain=m.get("plain", ""), term=m.get("term", ""), **API)
            if uid in nodes and any(nodes[uid][k]!=v for k,v in node.items()):
                raise ValueError("Resolve conflicting descriptions of " + uid)
            stored = nodes.setdefault(uid,dict(**node, occurrences=[]))
            if occurrence not in stored["occurrences"]:
                stored["occurrences"].append(occurrence)
            for e in m.get("edges", []):
                edge = {k:e[k] for k in ("from","to","predicate","reason","source","date","operation","crossing","crossingReason","flags")}
                if uid != edge["from"]:
                    raise ValueError("Mismatched edge")
                edge.update(API, independence=e.get("independence"), interpretation=e.get("interpretation"), run=run, source_hash=m.get("sourceHash"), slot=e.get("slot"))
                eid = e.get("id") or "E-"+revision(edge)
                if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}",eid) or eid in nodes:
                    raise ValueError("Invalid edge ID")
                edge["id"] = eid
                if edges.setdefault(eid,edge) != edge:
                    raise ValueError("Conflicting edge " + eid)
    if nodes.keys() & edges.keys():
        raise ValueError("Duplicate ID")
    for node in nodes.values():
        node["occurrences"].sort(key=revision)
    for edge in edges.values():
        edge["flags"] = link_flags(edge,nodes)
    return dict(nodes=list(nodes.values()), edges=list(edges.values()))


def public(graph, approval):
    reviewed = evaluate(graph,approval)
    def approved(items, fields):
        for item in items:
            if item["layer"] != "framework":
                continue
            release = approval[item["revision"]].get("publish_by")
            if name(release):
                yield {**{k:item[k] for k in fields}, "reviewer":release, "status":"published","layer":"framework"}
    nodes = list(approved(reviewed["nodes"], ("id","label","plain","kind","term","classes","domains","orders","finding")))
    ids = {n["id"] for n in nodes}
    edges = [e for e in approved(reviewed["edges"], ("id","from","to","predicate","reason","source","date","operation","crossing","crossingReason","flags","independence","interpretation"))
             if e["from"] in ids and e["to"] in ids]
    return dict(nodes=nodes,edges=edges)


def render(graph, edition):
    if any(i.get("layer")!="framework" or i.get("status")!="published" for i in graph["nodes"]+graph["edges"]):
        raise ValueError("Only released framework records may be rendered")
    if not graph["nodes"]:
        raise ValueError("No approved objects")
    template = Path(__file__).with_name("reader.html").read_text()
    return template.replace("DATA_GOES_HERE", embedded(dict(**graph, edition=edition)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["research","extract","review","vault","refresh","public"])
    parser.add_argument("notes", type=Path, nargs="+")
    parser.add_argument("--approvals",type=Path)
    parser.add_argument("--edition",type=Path)
    parser.add_argument("-o",type=Path,required=True)
    args = parser.parse_args()
    if args.mode in ("research","extract"):
        path, = args.notes
        output = research(path) if args.mode=="research" else json.dumps(read(path),indent=2,ensure_ascii=False)
    else:
        graph = collect(args.notes)
        if args.mode in ("vault","refresh"):
            from vault import write_vault, refresh_vault
            ledger = json.loads(args.approvals.read_text()) if args.approvals else {}
            if args.mode=='refresh' and not args.approvals:
                parser.error('Refresh requires an explicit decisions file. Use {} for a proposal-only vault.')
            build=write_vault if args.mode=='vault' else refresh_vault
            build(evaluate(graph,ledger),args.o)
            raise SystemExit
        if args.mode=="review":
            graph=evaluate(graph,{})
            output = json.dumps({i["revision"]:i for i in graph["nodes"]+graph["edges"]},indent=2,ensure_ascii=False)
        else:
            if not args.approvals or not args.edition:
                parser.error("Public export requires approvals and public edition copy")
            output = render(public(graph,json.loads(args.approvals.read_text())), json.loads(args.edition.read_text()))
    with args.o.open("x", encoding="utf-8") as f:
        f.write(output)
