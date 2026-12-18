// Run after npm run build. No Obsidian installation or private vault required.
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
class TFile {
  constructor(path, body, cache = {}) {
    Object.assign(this, {
      path,
      body,
      cache,
      name: path.split("/").pop(),
      stat: { mtime: 1700000000000 },
    });
  }
}
class TFolder {}
const files = new Map();
const put = (path, body, cache) => {
  const f = new TFile(path, body, cache);
  files.set(path, f);
  return f;
};
const term = put(
  "definitions/MEQU.04.AGAPE.md",
  "---\ntags: [faith]\n---\n# Love",
  {
    frontmatter: {
      tags: ["faith"],
      id: "MEQU.04.AGAPE",
      type: "Term/Definition",
    },
  },
);
const paper = put("Paper.md", "#faith\n#faith #faith\nfaithful", {
  tags: [0, 7, 14].map((offset) => ({
    tag: "#faith",
    position: { start: { offset, line: offset ? 1 : 0 } },
  })),
});
put("_refs/Love.md", paper.body, paper.cache);
put("old/output.md", "<!-- concept-dashboard:start -->", paper.cache);
const vault = {
  adapter: { getBasePath: () => __dirname },
  getMarkdownFiles: () => [...files.values()].filter((f) => f instanceof TFile),
  getAbstractFileByPath: (p) => files.get(p),
  cachedRead: (f) => f.body,
  createFolder: (p) => files.set(p, new TFolder()),
  create: (p, text) => {
    assert.ok(!files.has(p));
    return put(p, text, paper.cache);
  },
  process: (f, fn) => (f.body = fn(f.body)),
};
const api = {
  TFile,
  TFolder,
  PluginSettingTab: class {},
  FuzzySuggestModal: class {},
  Plugin: class {
    manifest = { dir: "." };
    app = {
      vault,
      metadataCache: { getFileCache: (f) => f.cache },
      fileManager: { generateMarkdownLink: (f) => "[[" + f.path + "]]" },
    };
    loadData() {}
    addCommand() {}
    addSettingTab() {}
  },
  Notice: class {
    hide() {}
    setMessage() {}
  },
  normalizePath: (p) => p,
  parseFrontMatterTags: (fm) => fm?.tags.map((t) => "#" + t),
};
const mod = {};
new Function(
  "module",
  "require",
  "__dirname",
  fs.readFileSync(path.join(__dirname, "main.js"), "utf8"),
)(mod, (k) => (k === "obsidian" ? api : require(k)), __dirname);
async function run() {
  const dashboard = new mod.exports.default();
  await dashboard.onload();
  const scan = () => dashboard.tagExtractor.extractAllTags();
  const snapshot = await scan();
  assert.deepEqual(
    snapshot.get("#faith").map((t) => t.lineNumber),
    [1, 1, 2, 2],
  );
  assert.equal(
    await dashboard.generateDashboardForTag("#faith", snapshot),
    true,
  );
  const f = files.get("_Dashboards/faith.md");
  assert.ok(f.body.includes("[[" + term.path + "]]"));
  f.body = "personal\r\n" + f.body + "footer";
  assert.equal((await scan()).get("#faith").length, 4);
  assert.equal(
    await dashboard.generateDashboardForTag("#faith", snapshot),
    true,
  );
  assert.ok(f.body.startsWith("personal\r\n") && f.body.endsWith("footer"));
  for (const old of [
    "private",
    f.body + f.body,
    f.body.replace("%23faith", "%23other"),
  ]) {
    f.body = old;
    const log = console.error;
    try {
      console.error = () => {};
      assert.equal(
        await dashboard.generateDashboardForTag("#faith", snapshot),
        undefined,
      );
      assert.equal(f.body, old);
    } finally {
      console.error = log;
    }
  }
  assert.equal(paper.body, "#faith\n#faith #faith\nfaithful");
  console.log("Analytics vault fixture passed");
}
run().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
