const { test } = require("node:test");
const assert = require("node:assert/strict");
const {
  types,
  template,
  resolveTerm,
  scanner,
  inside,
  orderBy,
  update,
  render,
} = require("./core.cjs");
const m = {
  id: "MEQU.04.AGAPE",
  label: "Love",
  type: types[0],
  aliases: ["charity", "gift", "C++"],
  context_needed: ["gift"],
  greek: { lemma: "ἀγάπη" },
  hebrew: { lemma: "אהבה" },
};
const o = { m, path: "One.md", file: { basename: "One" } };
test("distinct object templates keep IDs, aliases and language records", () => {
  for (const t of types) {
    const note = template(t, m.id, m.label);
    assert.ok(note.includes("aliases: []"));
    assert.ok(note.includes(m.id));
    assert.equal(note.includes("strongs:"), t === types[0]);
  }
  assert.match(template("Operator", "A", "B"), /symbol:/);
});
test("Unicode, boundaries, one alias list, context flags and source lines", () => {
  const rows = scanner(m, 1)(
    o,
    "---\r\nlabel: Love\r\n---\r\nBefore. Charity! After. Later.\r\n\r\nGift.\n\nἀγάπη\n\nאהבה\n\nC++\n\nlovely",
  );
  assert.deepEqual(
    rows.map((x) => x.line),
    [4, 6, 8, 10, 12],
  );
  assert.equal(rows[0].text, "Before. Charity! After.");
  assert.equal(rows[1].check, true);
  assert.equal(resolveTerm([o], "CHARITY"), o);
  assert.equal(resolveTerm([o, o], "gift"), null);
  assert.match(render(rows), /Check sense/);
  assert.match(render(rows), /One · L6/);
  assert.equal(
    scanner(m, "Paragraph")(o, "First.\nLove. Last.\n\nMore.")[0].text,
    "First.\nLove. Last.",
  );
});
test("regeneration preserves surrounding bytes and refuses collisions", () => {
  const block = update("", "old", m.id);
  const before = "my words\r\n" + block + "my end";
  assert.equal(update(before, "new", m.id), before.replace("old", "new"));
  for (const x of [
    "private",
    block + block,
    block.slice(0, -6),
    block.replace(m.id, "OTHER"),
  ])
    assert.throws(() => update(x, "new", m.id));
  assert.throws(() => update(block, "<!-- refs:end -->", m.id));
});
test("scope and stable order with missing metadata last", () => {
  assert.ok(inside({ ...o }, "Paper", o));
  const x = {
    m: { book: "John", id: "MEQU.01.X", date: "2025", type: "Evidence" },
    path: "X",
  };
  const y = {
    m: { book: "Genesis", id: "MEQU.02.Y", date: "2023", type: "Claim" },
    path: "Y",
  };
  assert.ok(
    inside(x, "Series", o) &&
      inside(x, "Scripture", o) &&
      !inside(x, "Paper", o) &&
      inside(x, "Vault", o),
  );
  for (const mode of ["Scripture", "Role", "Chronological", "Series"]) {
    const items = [x, y, o].map((o) => ({ o, line: 1 })).sort(orderBy(mode));
    assert.equal(items[0].o, mode === "Series" ? x : mode === "Role" ? o : y);
  }
});
