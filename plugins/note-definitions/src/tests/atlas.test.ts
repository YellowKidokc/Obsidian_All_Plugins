import { App, TFile } from "obsidian";
import { AtomicDefParser } from "src/core/atomic-def-parser";
import { DefFileUpdater } from "src/core/def-file-updater";
jest.mock("src/settings", () => ({
	getSettings: () => ({defFileParseConfig: {autoPlurals:true}}),
}));
jest.mock("src/core/def-file-manager", () => ({}));
test("Atlas hover uses the label, filters uncertain senses and protects the body", async () => {
	const app = new App();
	const file = {basename:"MEQU.04.AGAPE",path:"definitions/MEQU.04.AGAPE.md"} as TFile;
	jest.spyOn(app.metadataCache,"getFileCache").mockReturnValue({
		frontmatter:{type:"Term/Definition",id:file.basename,label:"Love",plain_meaning:"Care",
			aliases:["charity","gift"],context_needed:["Gift"],greek:{lemma:"ἀγάπη"}}
	});
	const [def] = await new AtomicDefParser(app,file).parseFile("Private notes");
	expect(def).toMatchObject({word:"Love",definition:"Care",aliases:["charity","ἀγάπη"],linkText:file.path});
	const modify = jest.spyOn(app.vault,"modify");
	await new DefFileUpdater(app).updateDefinition(def);
	expect(modify).not.toHaveBeenCalled();
});
