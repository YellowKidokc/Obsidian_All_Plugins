---
generated_copy: true
method_version: "2.3"
---
# How the methods work

Each numbered file in this paper has a method here, named after it (`12_CLAIMS_METHOD.md` fills `12_CLAIMS.md`). A method is the instruction an AI call follows: what to read, the steps, what to write, when it is done, and what never to do. These files are also the prompts the automation sends.

**Who acts where.** Files 00 to 05 are David's action files. Files 10 to 21 are filled by AI calls. `01_ACTION.md` is generated and lists what is waiting on David right now.

**One paper, three registers.** `00_<id>.md` is the main paper (college register). `00_<id>.FORMAL.md` is the formal paper (doctoral) and `00_<id>.PLAIN.md` is the plain paper (high school). All three share the same claim IDs, so a claim can be traced from the plain sentence to the formal proposition.

**API calls.** The `_API_CALLS` folder holds one placeholder per call (`API_01_CLAIMS__PLACEHOLDER.md` ...). When a call runs, `paper_kit.py api-record` replaces the placeholder with `API_01_CLAIMS__<model>__<date>.md`, puts the raw JSON in the Backside, and logs the run. The series `04_API_CALL_CATALOG.md` lists every call and why it is useful.

The masters live once in the template kit (`_METHODS/`). The copies here are refreshed by `paper_kit.py methods`, so an edit here would be overwritten. Change the master.
