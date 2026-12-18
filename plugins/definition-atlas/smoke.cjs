// Exercise the distributed bundle with an isolated DOM and a memory-only vault.
const assert = require("node:assert/strict");
const { JSDOM } = require("jsdom");
const { window } = new JSDOM("<body></body>");
const document = window.document;
Object.assign(window.HTMLElement.prototype, {
  createEl(tag, opts = {}) {
    const el = document.createElement(tag);
    if (opts.text) el.textContent = opts.text;
    for (const [k, v] of Object.entries(opts.attr || {})) el.setAttribute(k, v);
    for (const k of ["value", "type", "placeholder"])
      if (opts[k]) el[k] = opts[k];
    this.append(el);
    return el;
  },
  createDiv(cls = "") {
    let el = this.createEl("div");
    el.className = cls;
    return el;
  },
  empty() {
    this.replaceChildren();
  },
  addClass(x) {
    this.classList.add(x);
  },
});
let modal,
  panel,
  cmd = {},
  errors = [],
  saved,
  post;
const disk = {},
  files = [
    {
      path: "One.md",
      basename: "One",
      m: {
        type: "Term/Definition",
        label: "Love",
        aliases: ["charity"],
        plain_meaning: "Care",
        id: "MEQU.01.LOVE",
      },
    },
  ];
const workspace = {
  on() {},
  getLeavesOfType: () => [],
  getActiveFile: () => files[0],
  onLayoutReady: (f) => f(),
  getLeaf: () => ({ openFile() {} }),
};
const app = {
  workspace,
  metadataCache: { on() {}, getFileCache: (f) => ({ frontmatter: f.m }) },
  vault: {
    getMarkdownFiles: () => files,
    cachedRead: async () => "Charity.",
    createFolder() {},
    create(path, text) {
      disk[path] = text;
      return { path };
    },
    getAbstractFileByPath() {},
    adapter: {
      exists: (p) => p in disk,
      mkdir() {},
      write: (p, v) => (disk[p] = v),
      read: (p) => disk[p],
      append: (p, v) => (disk[p] = (disk[p] || "") + v),
    },
  },
};
const mock = {
  Modal: class {
    constructor() {
      this.modalEl = document.body.createDiv();
      this.contentEl = this.modalEl.createDiv();
    }
    setTitle() {}
    open() {
      modal = this.contentEl;
    }
    close() {
      this.modalEl.remove();
    }
  },
  Plugin: class {
    app = app;
    loadData() {
      return saved;
    }
    saveData(x) {
      saved = x;
    }
    registerView(id, f) {
      panel = f();
    }
    addCommand(c) {
      cmd[c.id] = c.callback;
    }
    registerEvent() {}
    addRibbonIcon() {}
    registerMarkdownPostProcessor(f) {
      post = f;
    }
  },
  ItemView: class {
    contentEl = document.body.createDiv();
  },
  Notice: class {
    constructor(msg) {
      errors.push(msg);
    }
  },
  requestUrl: async (opts) => {
    assert.match(opts.url, /api.deepseek.com/);
    return {
      status: 200,
      json: {
        choices: [
          {
            message: { content: '{"tag":"NOTE","result":"Consider context"}' },
          },
        ],
      },
    };
  },
};
const bundle = { exports: {} };
new Function(
  "require",
  "module",
  "exports",
  require("fs").readFileSync(__dirname + "/main.js", "utf8"),
)(
  (name) => {
    assert.equal(name, "obsidian");
    return mock;
  },
  bundle,
  bundle.exports,
);
const click = async (el, text) => {
  const b = [...el.querySelectorAll("button")].find((b) =>
    b.textContent.includes(text),
  );
  assert.ok(b, text);
  await b.onclick();
  assert.deepEqual(errors, []);
};
function fill(...values) {
  modal
    .querySelectorAll("input:not([type=search])")
    .forEach((el, i) => (el.value = values[i] || ""));
}
async function run() {
  const plugin = new bundle.exports.default();
  await plugin.onload();
  cmd.categories();
  await click(modal, "Add category");
  fill("Lemma", "Track a word", "stem, root");
  await click(modal, "Save template");
  assert.equal(saved.custom[0].name, "Lemma");
  fill("Example", "MEQU.05.EXAMPLE");
  await click(modal, "Create draft");
  assert.match(disk["MEQU.05.EXAMPLE.md"], /stem:\nroot:/);
  cmd.categories();
  fill("Love", "MEQU.04.AGAPE");
  await click(modal, "Create draft");
  assert.match(disk["definitions/MEQU.04.AGAPE.md"], /def-type: atomic/);
  await panel.onOpen();
  await click(panel.contentEl, "Read everything");
  modal.querySelectorAll("select")[1].value = "Paper";
  await click(modal, "Generate reading");
  assert.match(disk["_refs/Love.md"], /One · L1/);
  const el = document.body.createDiv(),
    a = el.createEl("a");
  a.className = "internal-link";
  a.dataset.href = "def:charity";
  post(el, { sourcePath: "One.md" });
  assert.equal(a.title, "Care");
  await click(panel.contentEl, "Define");
  fill("mock-key");
  await click(modal, "Send to DeepSeek");
  assert.match(
    disk[".APICALLS/25_ROT/ledger.csv"],
    /"NOTE","Consider context".*"N"/,
  );
  assert.ok(
    Object.keys(disk).some(
      (k) => k.endsWith(".json") && JSON.parse(disk[k]).state === "unreviewed",
    ),
  );
  assert.ok(!JSON.stringify(disk).includes("mock-key"));
  console.log("Bundle smoke passed");
}
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
