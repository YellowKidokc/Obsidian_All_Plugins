"""Render an API_15 graph JSON into the self-contained Classification Graph page.

Usage:  python render_graph.py GRAPH.json [OUT.html]
Drag-and-drop: drop a graph .json onto RENDER_GRAPH.bat.
The page needs no server and no internet; open it in any browser."""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIERS_OK = set(range(6))
PARTS_OK = {"initial_condition", "agent", "state", "boundary", "operator", "rule", "conservation_law", "observable"}
WARRANTS_OK = {"proved", "cond", "adm", "unv", "disp", "fail"}


def check(g):
    """Fix what can be fixed, report the rest. Never drops a node silently."""
    notes = []
    ids = set()
    import re as _re
    first = lambda v: _re.split(r"[\s(,;:]", str(v).strip().lower(), maxsplit=1)[0] if v is not None else v
    for n in g["nodes"]:
        # models sometimes add commentary after the value ("adm (paper states ...)"): keep the first word
        if n.get("w") not in WARRANTS_OK and first(n.get("w")) in WARRANTS_OK:
            n["w"] = first(n["w"])
        if n.get("part") not in PARTS_OK and first(n.get("part")) in PARTS_OK:
            n["part"] = first(n["part"])
        n.setdefault("layer", "api")
        n.setdefault("obs", [])
        n.setdefault("claim", n.get("t", ""))
        if n.get("tier") not in TIERS_OK:
            notes.append(f"{n['id']}: tier {n.get('tier')!r} not 0-5, set to 4"); n["tier"] = 4
        if n.get("part") not in PARTS_OK:
            notes.append(f"{n['id']}: part {n.get('part')!r} unknown, set to rule"); n["part"] = "rule"
        if n.get("w") not in WARRANTS_OK:
            notes.append(f"{n['id']}: warrant {n.get('w')!r} unknown, set to unv"); n["w"] = "unv"
        ids.add(n["id"])
    keep = []
    for e in g["edges"]:
        e.setdefault("layer", "api")
        if e.get("from") in ids and e.get("to") in ids:
            keep.append(e)
        else:
            notes.append(f"edge {e.get('from')} -> {e.get('to')} ({e.get('type')}): endpoint not on map, left out")
    g["edges"] = keep
    return notes


def render(src, out=None):
    g = json.loads(Path(src).read_text(encoding="utf-8"))
    notes = check(g)
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    data = json.dumps(g, ensure_ascii=False).replace("</", "<\\/")
    html = tpl.replace("/*__DATA__*/", data, 1)
    out = Path(out) if out else Path(src).with_suffix(".html")
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out}  ({len(g['nodes'])} claims, {len(g['edges'])} lines)")
    for m in notes:
        print("  note:", m)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
