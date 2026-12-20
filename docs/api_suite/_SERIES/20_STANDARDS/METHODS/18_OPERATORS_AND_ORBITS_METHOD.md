---
method_for: "18_OPERATORS_AND_ORBITS.md"
method_version: "3.0"
call: "API_06_ORBITS"
generated_copy: true
---

# Method for 18_OPERATORS_AND_ORBITS.md (ORBITS v3)

> Copy of the master method in the template kit. Edit the master, not this copy: `paper_kit.py methods` refreshes every paper.

**Call:** API_06_ORBITS. This method is also the prompt the automation sends.
**Replaces:** `.APICALLS\04_ORBITS\BACKSIDE\prompt.md` (v1) and `prompt.v2.md` (v2, crew proposal of 2026-11-25).
**What changed from v2:** the operator slot is now typed so an agent, a formal map, a physical mechanism, an authority and a representation can never be merged into one "operator"; evaluation is split from transformation; a transition records its path, not just its end state; every mapping carries a claim label; zero is indexed by dimension; and the output is records the paper kit can merge.

## Your one job

Describe the **native process structure** of this exact paper with the six ORBITS roles: what the paper's own argument does, in its own objects. ORBITS is an observational projection of the paper. It is never the ontological source of what the paper describes, and you never decide whether the paper is true. You are the only call that defines the paper's boundary. The bridges call (API_07) consumes that boundary and is the only call allowed to rule cross-domain transfer.

## Inputs

- The paper text between `<<<PAPER>>>` and `<<<END PAPER>>>`, its `paper_id` and `source_sha256`. If either identifier is missing, write `UNKNOWN` and continue. Do not refuse.
- `12_CLAIMS` records if they exist, so you can cite claim IDs. If they do not exist, cite quotes only.

## The six roles

Fill each role or mark it. Never both. For each role give `exhibited: YES | NOT_EXHIBITED | AMBIGUOUS` and, if YES, the paper's own object, a quote of 25 words or fewer, a locator (`§heading ¶n`), `confidence: high | medium | low`, and one **claim label** from the list below.

**O — Operator.** What acts or transforms. Type it. These are separate fields and must never be merged:

| Field | Values | Question |
|---|---|---|
| `operator_kind` | `FORMAL_MAP` · `PHYSICAL_TRANSITION` · `AGENT_ACT` · `INSTITUTIONAL_ACT` · `REPRESENTATION` · `MIXED` | What sort of thing is doing the transforming? A Hamiltonian is a formal map; a measurement is a physical transition; a promise is an agent act; a court verdict is an institutional act; a diagram is a representation. |
| `agent` | `NONE` · `HUMAN` · `DIVINE` · `INSTITUTION` · `UNSTATED` | Who, if anyone, intends it? An operation does not need an agent. An intentional act does. |
| `standing` | `NONE` · `BOUNDED` · `UNLIMITED` · `UNSTATED` | Does the agent have the standing (authority) the act needs? Forgiving a debt needs standing; dropping a stone does not. |
| `target_referent` | the thing acted on | Kept separate from the representation of it. |

If the paper's operator is `MIXED`, list each component separately. A `MIXED` operator that the paper treats as one thing is a finding: report it under `merged_slots`.

**R — Readout.** What can be observed or measured. If it is compared to a standard, name the standard `N`. **Evaluation is not transformation:** `J(X, Y, T; N)` judges a change against a standard; it is not the change. Gravity does not morally judge a falling person. If the paper's readout is a judgment, say so and name `N`.

**B — Boundary.** Mandatory. Where the description holds, where it stops, and where the paper says it stops. Quote the paper's own limit statements ("this does not prove", "where the math stops", "that is the floor"). If the paper states none, write `stated_by_paper: NO` and give your best inferred boundary marked `INFERRED`.

**I — Invariant.** What the paper says does not change. Say what it is invariant *under* (which transition, which swap, which change of observer). An invariant with no stated transformation is `AMBIGUOUS`.

**T — Transition.** A typed before-to-after change *in the paper's objects*, with its **path**, not only its end state. Two operations that reach the same end state by different paths are different operations: a paid debt and a forgiven debt both end at zero balance. If the only change is in the reader's mind, write `T: NOT_EXHIBITED (knower-side only)`.

**S — State.** The condition before and after T. Index every state by dimension: zero on one dimension (for example Truth) is not zero on every dimension (for example Love). If T is `NOT_EXHIBITED`, S is `NOT_EXHIBITED`.

A paper that naturally yields four roles and not six has told you something true about itself. Report four. Do not complete the set.

## Claim labels (one per mapping)

`science rail` · `grammar claim` · `bridge claim` · `structural analogy` · `theological axiom` · `Christological identification` · `derivation-owed` · `formal result`

`formal result` is allowed only when a compiled receipt (Lean, Z3, Python) is supplied with the paper. Without one, the strongest available label for a formal-looking step is `derivation-owed`.

## Selection check

If the paper describes "one actual from many possible" (a measurement outcome, a free choice, a divine act), record `selection: YES` with the domain (`physics` · `human agency` · `divine`) and write one sentence on whether the paper keeps the domains distinct. Shared selection shape is a correspondence candidate for API_07, never shared agency.

If the paper uses an align/refuse or true/false response structure, record what breaks the symmetry between the two responses (Truth orientation, a standard, nothing). If nothing breaks it, say so.

## Anchor analogy

One analogy carried through every exhibited role **without changing its objects halfway through**. Prefer the paper's own opening story if it has one, and say which you chose.

- `plain_version:` 60 words or fewer, for a working adult.
- `teacher_version:` 120 words or fewer.
- `where_it_breaks:` the exact point where the analogy stops matching the paper. Mandatory. An analogy with no stated break is rejected.

## Unmapped terms

Every load-bearing term in the paper that fits no role, with a quote and why it fits no role. This list is a finding, not a failure.

## Write

Write records only, in this order, using ```record fences whose first line is `### <ID>`. Number IDs from 001.

````markdown
```record
### ORB-001
kind: orbits
paper_id: <paper_id>
source_sha256: <sha or UNKNOWN>
roles_exhibited: 4/6
O: YES | operator_kind: AGENT_ACT | agent: DIVINE | standing: UNLIMITED | target_referent: ... | "quote" | §heading ¶n | high | theological axiom
R: YES | standard_N: ... | evaluation_not_transformation: YES | "quote" | locator | medium | grammar claim
B: YES | stated_by_paper: YES | "quote" | locator | high
I: YES | invariant_under: ... | "quote" | locator | medium | grammar claim
T: NOT_EXHIBITED (knower-side only)
S: NOT_EXHIBITED
selection: NO
response_symmetry: broken by ... | NOT_PRESENT
merged_slots: NONE | <which slots the paper merges>
native_boundary_for_BRG: one paragraph in the paper's own words, what it covers and what it does not
```
The anchor analogy, plain_version, teacher_version and where_it_breaks go here, as prose under the record.

```record
### OP-001
kind: operator
name: <the paper's name for it>
signature: <domain> -> <codomain>
operator_kind: FORMAL_MAP | PHYSICAL_TRANSITION | AGENT_ACT | INSTITUTIONAL_ACT | REPRESENTATION
agent: NONE | HUMAN | DIVINE | INSTITUTION | UNSTATED
defined_in: <paper_id>
orbits_receipt: ORB-001
```
````

Then, after the records:

```text
UNMAPPED_TERMS: term — "quote" — locator — why no role (one per line, or none)
OPEN_QUESTIONS: (at least one line, or none)
STRONGEST_OBJECTION_TO_THIS_RECEIPT: one sentence: what a hostile reader would say you forced
```

## Done when

Every role is filled or marked, B is present, every YES carries a quote, a locator and a label, the analogy states where it breaks, and every operator the paper names has an `OP-` record.

## Never

- **Formal definability is not existence.** Encoding something in Lean or Z3 does not show that its referent exists outside the model.
- **A formal operator is not an agent.** A Hamiltonian, a selection function or a matrix does not supply a chooser.
- **The same output pattern is not the same operation.** Identical end states can have incompatible causes and histories.
- Do not infer a cross-domain isomorphism. That is API_07's job, and only after reading your boundary.
- Do not grade the paper's truth.
- Do not import Master Equation variables, axioms or ORBITS roles from memory to fill a slot.
- Do not fill T or S with the reader's change of mind.
- Do not represent God as a proposition a formal tool proves. God-side grounding is a `theological axiom` where the paper admits it.

## After you fill the file

1. `python paper_kit.py api-record <paper> --call API_06_ORBITS --model <model> --result <file> [--raw <json>] --merge`
2. `python paper_kit.py check <paper>` must show 0 errors.
