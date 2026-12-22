-- @sig who=gpt-61 date=2026-12-20 role=author
import Std
namespace TruthOrder

-- Truth is supplied separately from its classification and review history.
inductive Order where
  | root | formal | empirical | historical | personal
structure Claim where
  order : Order
  content : Prop

-- An order label alone cannot decide whether a claim is true.
theorem noLabelOracle :
    ¬ ∃ judge : Order → Prop, ∀ c : Claim, judge c.order ↔ c.content := by
  rintro ⟨judge, h⟩
  exact (h ⟨.formal, False⟩).mp ((h ⟨.formal, True⟩).mpr trivial)

-- A rule plus true premises carries truth. A link alone supplies no rule.
theorem soundStep (p q : Claim) (rule : p.content → q.content)
    (hp : p.content) : q.content := rule hp

theorem sameOutcomeDoesNotIdentifyGround :
    ¬ (∀ p q : Prop, (p → q) → q → p) := by
  intro h
  exact h False True (fun _ => trivial) trivial

-- Removing a necessary premise blocks a route, not every possible route.
theorem otherRoute (p q r : Prop) (_ : ¬ p) (hq : q) (h : q → r) : r := h hq

-- A graph projection cannot admit an edge without both endpoints.
def visible (edge src dst : Bool) := edge && src && dst
theorem noHiddenEndpoint (e a b : Bool) (h : visible e a b = true) :
    e = true ∧ a = true ∧ b = true := by
  cases e <;> cases a <;> cases b <;> simp_all [visible]
#print axioms noLabelOracle
#print axioms soundStep
#print axioms sameOutcomeDoesNotIdentifyGround
#print axioms otherRoute
#print axioms noHiddenEndpoint
end TruthOrder
