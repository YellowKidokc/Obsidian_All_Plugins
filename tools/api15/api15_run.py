"""API_15_CONNECTION_MAP runner: one paper in, a classification graph out.

Usage:  python api15_run.py PAPER.md [OUT_DIR]
Drag-and-drop: drop a paper .md onto RUN_API15.bat.

Needs an OpenAI-compatible chat endpoint. Set (environment or a .env file next to this script):
  API15_KEY       your key (falls back to DEEPSEEK_API_KEY, then OPENROUTER_API_KEY)
  API15_BASE_URL  default https://api.deepseek.com/v1  (OpenRouter: https://openrouter.ai/api/v1)
  API15_MODEL     default deepseek-chat
  API15_WORKERS   parallel calls for pass 1, default 30

Passes (see docs/API_15_CONNECTION_MAP.md):
  1  inventory  - per chunk of paragraphs, in parallel: objects + every occurrence + its role
  1b merge      - one call: which object ids name the same thing
  2  relations  - whole paper: typed edges, each with the quote that makes it
  3  self-check - whole paper: obstructions, silent dead ends, crossings, what changes the paper
Everything produced is layer "api" (a proposal) until the crew promotes it."""
import json, os, re, sys, time, datetime, urllib.request, urllib.error
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_graph
sys.path.insert(0,str(HERE.parent / 'obsidian-suite'))
from machine import SOURCE_RULE, normalize, footer

# ---------- config ----------
def load_env():
    f = HERE / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))
if __name__=="__main__": load_env()
KEY = os.environ.get("API15_KEY") or os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
BASE = os.environ.get("API15_BASE_URL", "https://api.deepseek.com/v1").rstrip("/")
MODEL = os.environ.get("API15_MODEL", "deepseek-chat")
WORKERS = int(os.environ.get("API15_WORKERS", "30"))

TEAM = ("You are part of David Lowe's research team working on the Theophysics framework. "
        "\"I don't know\" is welcome and better than being wrong. Quote the paper for every object and edge; "
        "if you cannot quote it, it does not go in the main output. Mark anything you infer as inferred. "
        "Reply with JSON only, no prose outside the JSON.")

VOCAB = """Vocabulary (use exactly these values):
domains: Foundational | Language | Reasoning | Architecture | Mathematics | Scripture | Evidence | Academic | Apologetics | Worldviews | Personal | Media | Historical | Review
Use at least one domain. Preserve a boundary, purpose and regime where applicable. Law 9 moral conservation remains an analogy.
kind: claim | definition | question | answer | derivation | equation | source | verse | event | person | story | media | worldview | environment | purpose | perspective | operator
part (what job it does in the system): initial_condition | agent | state | boundary | operator | rule | conservation_law | observable
tier (depth): 0 the one axiom (God is) | 1 first consequences | 2 presuppositions | 3 named premises and boundaries | 4 derived | 5 bridges and tests
order (truth order): 0 God | 1 formal (logic+math) | 2 empirical | 3 historical | 4 personal
warrant w: proved (checked step by step, e.g. Lean) | cond (proved if a named premise holds) | adm (admitted openly as a starting point) | unv (stated, unchecked) | disp (disputed: a real problem is on record) | fail (tested and failed)
role (per occurrence): premise | conclusion | evidence | interpretation | objection | illustration | definition-use | question | answer
edge type: defines | depends_on | derived_from | supports | contradicts | qualifies | illustrates | presupposes | corresponds_to | independently_confirms | predicts | fulfills | cites | challenges | replaces | revises | belongs_to
operation: derivation | investigation | convergence | inversion | uniqueness
obstruction type: missing bridge | type mismatch | definitional conflict | scale mismatch | known countermodel ; severity: FATAL | OPEN | RESOLVED"""


# ---------- model call ----------
def call(system, user, tries=3):
    if not KEY:
        sys.exit("No API key. Set API15_KEY (or DEEPSEEK_API_KEY / OPENROUTER_API_KEY), or put it in tools/api15/.env")
    system += "\n" + SOURCE_RULE
    body = json.dumps({"model": MODEL, "temperature": 0.2,
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(BASE + "/chat/completions", data=body, method="POST",
                                         headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                txt = json.loads(r.read())["choices"][0]["message"]["content"]
            return normalize(parse_json(txt))
        except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as e:
            last = e
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"model call failed after {tries} tries: {last}")


def parse_json(txt):
    t = re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M).strip()
    a, b = t.find("{"), t.rfind("}")
    return json.loads(t[a:b + 1])


# ---------- paper ----------
def paragraphs(md):
    md = re.sub(r"^---\n.*?\n---\n", "", md, count=1, flags=re.S)
    paras = [p.strip() for p in re.split(r"\n\s*\n", md) if p.strip() and not re.fullmatch(r"[-=*_\s]+", p.strip())]
    return [(f"P{i+1:03d}", p) for i, p in enumerate(paras)]


def chunks(paras, limit=5000):
    out, cur, n = [], [], 0
    for pid, p in paras:
        if cur and n + len(p) > limit:
            out.append(cur); cur, n = [], 0
        cur.append((pid, p)); n += len(p)
    if cur:
        out.append(cur)
    return out


def numbered(paras):
    return "\n\n".join(f"[{pid}] {p}" for pid, p in paras)


# ---------- passes ----------
def pass1(chunk, prefix):
    user = f"""{VOCAB}

PASS 1 INVENTORY. Below are numbered paragraphs from one paper. List every object (claim, definition, question, equation, verse, person, event, etc.) that these paragraphs state or use, and every occurrence.
One object = one id, even if it appears many times; each appearance is its own occurrence with its own role.
Ids: "{prefix}.<short-kebab-slug>" built from the object's meaning (so the same thing gets the same id in other chunks).

Return JSON including a top-level sources array (empty if none). Use short quotes and concise claims and explanations.
{{"sources": [], "objects":[{{"id":"","kind":"","t":"short title","claim":"one sentence, in the paper's terms","plain":"ninth-grade explanation without using the word itself","part":"","tier":0,"order":0,"domains":[""],"w":"unv","regime":"within or change for operators","rcpt":"what in the paper backs it (proof name, verse, source) or empty"}}],
 "occurrences":[{{"object_id":"","paragraph_id":"P001","quote":"exact words from the paper","role":""}}]}}

PARAGRAPHS:
{numbered(chunk)}"""
    return call(TEAM, user)


def pass1b(objects, prefix):
    lst = "\n".join(f"{o['id']} | {o.get('t','')} | {o.get('claim','')}" for o in objects)
    user = f"""PASS 1b MERGE. These objects were listed from different parts of one paper. Some name the same thing in different words.
Return JSON {{"sources": [], "merge":{{"duplicate_id":"kept_id", ...}}}}. Only merge when they are truly the same claim or term. If none, return {{"sources": [], "merge":{{}}}}.

{lst}"""
    return call(TEAM, user)


def pass2(paras, objects, selected=None):
    inv = "\n".join(f"{o['id']} | {o.get('kind','')} | {o.get('t','')} | {o.get('claim','')}" for o in objects)
    user = f"""{VOCAB}

PASS 2 RELATIONS. Using the inventory and the full paper, write every connection the paper makes or clearly implies.
Direction: "from" needs/uses "to" (e.g. a theorem derived_from its premise; evidence supports a claim -> from=evidence, to=claim).
Rules: quote the span that makes each connection. independently_confirms must say why the lines are independent. supports from a source must name the interpretation it relies on. If the two objects have different truth orders, fill crossing as "a -> b" and give the reason in why. Supply separate independence_basis and interpretation fields. Law 9 moral conservation remains analogy until symmetry is named.
Connections you think SHOULD exist but the paper does not make go in proposed_by_model, never in edges.

Return JSON:
{{"sources": [], "edges":[{{"from":"","to":"","type":"","why":"one sentence","quote":"","operation":"","crossing":"","independence_basis":"","interpretation":""}}],
 "proposed_by_model":[{{"from":"","to":"","type":"","why":""}}]}}

INVENTORY:
{inv}

PAPER:
{numbered(paras)}"""
    if selected is not None:
        user+='\nOnly emit edges whose FROM id is in this subset: '+json.dumps(selected)
    try:
        return call(TEAM, user)
    except ValueError as exc:
        ids=selected if selected is not None else [o['id'] for o in objects]
        if 'Truncated response' not in str(exc) or len(ids)<2:raise
        print('15/16 Map · dividing long relation response into smaller groups',flush=True)
        mid=len(ids)//2
        pieces=[pass2(paras,objects,part) for part in (ids[:mid],ids[mid:])]
        return {k:[entry for piece in pieces for entry in piece.get(k,[])]
                for k in ('edges','proposed_by_model','sources')}



def pass3(paras, objects, edges):
    inv = "\n".join(f"{o['id']} | {o.get('t','')} | w={o.get('w')} | tier={o.get('tier')}" for o in objects)
    ed = "\n".join(f"{e['from']} -{e['type']}-> {e['to']}" for e in edges)
    user = f"""{VOCAB}

PASS 3 SELF-CHECK. Report, do not fix.
Return JSON:
{{"sources": [], "obstructions":{{"object_id":[["obstruction type","what breaks, one sentence","FATAL|OPEN|RESOLVED"]]}},
 "warrant_corrections":{{"object_id":"w value, only where pass 1 got it wrong"}},
 "silent_dead_ends":[{{"id":"","boundary_kind":"primitive axiom | original source | open question | unsupported claim"}}],
 "unjustified_crossings":[{{"from":"","to":"","problem":""}}],
 "contradictions":[{{"a":"","b":"","declared_in_paper":true,"note":""}}],
 "load_bearing_weak_points":[{{"id":"","why":""}}],
 "inversion":"what would have to be true for the paper's main claim to be false",
 "what_changes_the_paper":["three findings from this run that would actually change the paper"],
 "anything_to_say_about_this_system":""}}

INVENTORY:
{inv}

EDGES:
{ed}

PAPER:
{numbered(paras)}"""
    return call(TEAM, user)


# ---------- assembly ----------
def run(paper, out_dir=None, text=None, label=None, chunk_size=5000):
    paper = Path(paper)
    md = text if text is not None else paper.read_text(encoding="utf-8")
    title = re.search(r"^#\s+(.+)$", md, re.M)
    prefix = re.sub(r"[^A-Za-z0-9]+", "", paper.stem.split("_")[0])[:10] or "P"
    prefix = label or prefix
    paras = paragraphs(md)
    if not paras: raise ValueError("Empty paper")
    day = datetime.date.today().isoformat()
    tag = re.sub(r"[^A-Za-z0-9.-]+", "-", MODEL).upper()
    out = Path(out_dir) if out_dir else paper.parent / "02_API" / f"API_15_CONNECTION_MAP__{tag}_{day}"
    out.mkdir(parents=True, exist_ok=True)
    print(f"{len(paras)} paragraphs -> {out}")

    cks = chunks(paras, chunk_size)
    print(f"pass 1: {len(cks)} chunks, {min(WORKERS, len(cks))} at a time")
    if WORKERS==1:
        res=[]
        for index,chunk in enumerate(cks,1):
            print(f"15/16 Map · inventory {index} of {len(cks)}",flush=True)
            res.append(pass1(chunk,prefix))
    else:
        with ThreadPoolExecutor(max_workers=min(WORKERS, len(cks))) as ex:
            res = list(ex.map(lambda c: pass1(c, prefix), cks))
    objects, occ = {}, []
    for r in res:
        for o in r.get("objects", []):
            objects.setdefault(o["id"], o)
        occ += r.get("occurrences", [])
    print("15/16 Map · resolving repeated objects",flush=True)
    merge_result = pass1b(list(objects.values()), prefix) if len(objects)>1 else {}
    merge=merge_result.get("merge",{})
    if any(k not in objects or v not in objects or v in merge for k,v in merge.items()):
        raise ValueError("Unresolved merge. Inspect inventory.")
    for dup, keep in merge.items():
        if dup in objects and keep in objects and dup != keep:
            objects.pop(dup)
    for o in occ:
        o["object_id"] = merge.get(o.get("object_id"), o.get("object_id"))
    objs = list(objects.values())
    print(f"pass 1: {len(objs)} objects, {len(occ)} occurrences, {len(merge)} merged")

    print("15/16 Map · relationships",flush=True)
    r2 = pass2(paras, objs)
    ids = {o["id"] for o in objs}
    edges = [dict(e, layer="api") for e in r2.get("edges", []) if e.get("from") in ids and e.get("to") in ids]
    print(f"pass 2: {len(edges)} edges, {len(r2.get('proposed_by_model', []))} model proposals")

    print("15/16 Map · checking the argument",flush=True)
    r3 = pass3(paras, objs, edges)
    print("pass 3: self-check done")

    sources=[src for part in [*res,merge_result,r2,r3] for src in part.get("sources",[])]
    for o in objs+occ+edges:
        o.update(layer="api",promoted_by=None,promoted_date=None)
    roles = {}
    for o in occ:
        roles.setdefault(o.get("object_id"), Counter())[o.get("role", "")] += 1
    nodes = []
    for o in objs:
        oid = o["id"]
        nodes.append({
            "id": oid, "t": o.get("t", oid), "claim": o.get("claim", ""), "plain": o.get("plain", ""),
            "kind": o.get("kind"), "tier": o.get("tier"), "part": o.get("part"), "order": o.get("order"),
            "reg": ", ".join(o.get("domains") or []),
            "role": ", ".join(f"{k} x{v}" if v > 1 else k for k, v in roles.get(oid, Counter()).most_common()) or o.get("kind", ""),
            "w": r3.get("warrant_corrections", {}).get(oid, o.get("w", "unv")),
            "rcpt": o.get("rcpt", ""), "obs": r3.get("obstructions", {}).get(oid, []),
            "canon": "open", "layer": "api",
        })
    graph = {"meta": {"title": title.group(1).strip() if title else paper.stem,
                      "subtitle": f"API_15 connection map · {MODEL} · {day} · proposals until reviewed",
                      "paper": paper.name, "model": MODEL, "date": day},
             "nodes": nodes, "edges": edges}

    graph['sources']=sources
    normalize(graph)
    def w(name, data):
        (out / name).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    w("objects.json", objs); w("occurrences.json", occ); w("edges.json", edges)
    w("proposed_by_model.json", r2.get("proposed_by_model", [])); w("selfcheck.json", r3); w("graph.json", graph)

    sc = [f"# API_15 self-check: {graph['meta']['title']}", "",
          f"@sig who={MODEL} date={day} role=api", "",
          "## What changes the paper", *[f"- {x}" for x in r3.get("what_changes_the_paper", [])], "",
          "## Inversion", r3.get("inversion", ""), "",
          "## Silent dead ends", *[f"- {x.get('id')}: {x.get('boundary_kind')}" for x in r3.get("silent_dead_ends", [])], "",
          "## Unjustified crossings", *[f"- {x.get('from')} -> {x.get('to')}: {x.get('problem')}" for x in r3.get("unjustified_crossings", [])], "",
          "## Contradictions", *[f"- {x.get('a')} vs {x.get('b')} (declared: {x.get('declared_in_paper')}): {x.get('note')}" for x in r3.get("contradictions", [])], "",
          "## Load-bearing weak points", *[f"- {x.get('id')}: {x.get('why')}" for x in r3.get("load_bearing_weak_points", [])], "",
          "## Anything the model wanted to say", r3.get("anything_to_say_about_this_system", ""), ""]
    (out / "selfcheck.md").write_text("\n".join(sc)+footer(dict(graph,occurrences=occ,selfcheck=r3)), encoding="utf-8")
    html = render_graph.render(out / "graph.json", out / "CLASSIFICATION_GRAPH.html")
    print("done:", html)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
