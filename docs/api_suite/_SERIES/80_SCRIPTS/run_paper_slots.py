"""Run the 14 paper API slots on one paper folder.

Usage: python run_paper_slots.py "<paper folder>"
Reads each 02_API\\API_NN_*__PLACEHOLDER.md for its job (Produces / Method), uses the named
method file in _SERIES\\20_STANDARDS\\METHODS as the instructions, runs API_01 first, then the
rest in parallel with API_01's output as context. Writes API_NN_<SLOT>__<MODEL>_<DATE>.md next
to each placeholder. Never overwrites, never deletes. Key: DEEPSEEK_API_KEY (or API15_KEY)."""
import json, os, re, sys, time, datetime, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'tools'/'obsidian-suite'))
from machine import OUTPUT, report, footer
KEY = os.environ.get("API15_KEY") or os.environ.get("DEEPSEEK_API_KEY")
BASE = os.environ.get("API15_BASE_URL", "https://api.deepseek.com/v1").rstrip("/")
MODEL = os.environ.get("API15_MODEL", "deepseek-chat")
TAG = re.sub(r"[^A-Za-z0-9.-]+", "-", MODEL).upper()
DAY = datetime.date.today().isoformat()

TEAM = ("You are part of David Lowe's research team on the Theophysics framework (the God IS series). "
        "\"I don't know\" is welcome and better than being wrong. Quote the paper for what you claim it says. "
        "Mark anything you infer as inferred. Be direct; no praise. Write in Markdown.")

CLOSE = """

End your answer with these sections, in this order:
## What changes the paper
The findings from this run that would actually change the paper (at most five). This is the measure of the run.
## Inversion
What would have to be true for the paper's main claim to be false?
## Open floor
Is there anything you want to say about this system?"""


def call(user, tries=3):
    body = json.dumps({"model": MODEL, "temperature": 0.3,
                       "messages": [{"role": "system", "content": TEAM}, {"role": "user", "content": user}]}).encode()
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(BASE + "/chat/completions", data=body, method="POST",
                                         headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read())["choices"][0]["message"]["content"]
        except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as e:
            last = e; time.sleep(5 * (i + 1))
    return f"**Run failed after {tries} tries:** {last}"


def slot_job(ph: Path, methods: Path):
    t = ph.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"api_call:\s*\"?(API_\d+_[A-Z_]+)", t)
    slot = m.group(1) if m else ph.stem.split("__")[0]
    produces = (re.search(r"\*\*Produces:\*\*\s*(.+)", t) or [None, ""])[1]
    meth_name = (re.search(r"\[\[_METHOD/([^|\]]+)", t) or [None, ""])[1]
    names=re.findall(r"\[\[_METHOD/([A-Za-z0-9_]+)",t)
    method="\n".join((methods/(n+".md")).read_text(encoding="utf-8") for n in names)
    return slot, produces.strip(), meth_name, method


def run_slot(ph, paper_text, paper_id, methods, claims_context=""):
    slot, produces, meth_name, method = slot_job(ph, methods)
    out = ph.with_name(f"{slot}__{TAG}_{DAY}.md")
    if out.exists():
        return f"kept (exists): {out.name}"
    user = f"""API slot: {slot} for paper {paper_id}.

Your job: {produces or 'see the method below'}.

METHOD ({meth_name or 'none found'}):
{method if method else '(no method file found; do the job above as well as you can)'}
{('CLAIMS ALREADY EXTRACTED (API_01), use their IDs where they apply:' + chr(10) + claims_context[:12000]) if claims_context else ''}

PAPER:
{paper_text}
{CLOSE}"""
    data=report(json.loads(call(user+"\n"+OUTPUT).strip().removeprefix("```json").removesuffix("```")))
    result=data["report"]+footer(data)
    out.write_text(f"""---
paper_id: "{paper_id}"
api_call: "{slot}"
api_state: RAN
model: "{MODEL}"
date: "{DAY}"
layer: api
method: "{meth_name}"
---

@sig who={MODEL} date={DAY} role=api

# {slot}: {paper_id}

{result}
""", encoding="utf-8")
    return f"wrote {out.name} ({len(result)} chars)"


def main(folder):
    if not KEY:
        sys.exit("No key: set DEEPSEEK_API_KEY or API15_KEY")
    folder = Path(folder)
    series = folder.parent / "_SERIES"
    methods = series / "20_STANDARDS" / "METHODS"
    candidates=[p for p in folder.glob('01_*.md') if not re.search(r'media.?index|inventory|\.(FORMAL|PLAIN)\.',p.name,re.I)]
    if len(candidates)!=1: raise ValueError('Expected one unambiguous story manuscript')
    paper=candidates[0]
    paper_text = paper.read_text(encoding="utf-8", errors="replace")
    paper_id = re.sub(r"^01_", "", paper.stem).replace(".FORMAL", "")
    phs = sorted((folder / "02_API").glob("API_*__PLACEHOLDER.md"))
    first = [p for p in phs if p.name.startswith("API_01_")]
    rest = [p for p in phs if not p.name.startswith("API_01_")]
    print(f"{paper_id}: {len(phs)} slots, model {MODEL}", flush=True)
    claims = ""
    for p in first:
        print(run_slot(p, paper_text, paper_id, methods), flush=True)
        done = sorted((folder / "02_API").glob(f"API_01_*__{TAG}_{DAY}.md"))
        if done:
            claims = done[0].read_text(encoding="utf-8", errors="replace")
    with ThreadPoolExecutor(max_workers=13) as ex:
        for msg in ex.map(lambda p: run_slot(p, paper_text, paper_id, methods, claims), rest):
            print(msg, flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
