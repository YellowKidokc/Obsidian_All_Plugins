import { BaseDefParser } from "./base-def-parser";
import { App, TFile } from "obsidian";
import { Definition } from "./model";
import { DefFileType } from "./file-type";

export class AtomicDefParser extends BaseDefParser {
	app: App;
	file: TFile;

	constructor(app: App, file: TFile) {
		super();

		this.app = app;
		this.file = file;
	}

	async parseFile(fileContent?: string): Promise<Definition[]> {
		if (!fileContent) {
			fileContent = await this.app.vault.cachedRead(this.file);
		}

		const fileMetadata = this.app.metadataCache.getFileCache(this.file);
		let aliases: string[] = [];
		const fmData = fileMetadata?.frontmatter;
		if (fmData) {
			const fmAlias = fmData["aliases"];
			if (Array.isArray(fmAlias)) {
				aliases = fmAlias;
			}
		}
		const fmPos = fileMetadata?.frontmatterPosition;
		if (fmPos) {
			fileContent = fileContent.slice(fmPos.end.offset + 1);
		}

		const atlas = fmData?.type === "Term/Definition" && fmData.id && typeof fmData.label === "string";
		const word = atlas ? fmData.label : this.file.basename;
		const key = this.parseSettings.enableCaseSensitive ? word : word.toLowerCase();
		if (atlas) {
			// An implicit hover cannot disambiguate a flagged alias.
			const flagged = new Set((Array.isArray(fmData.context_needed) ? fmData.context_needed : [])
				.map((v: unknown) => String(v).normalize().toLowerCase()));
			aliases = [...new Set([...aliases, fmData.greek?.lemma, fmData.hebrew?.lemma]
				.filter(v => typeof v === "string" && v.trim() && !flagged.has(v.normalize().toLowerCase())))];
			fileContent = [fmData.plain_meaning, fmData.definition]
				.find(v => typeof v === "string" && v.trim()) || "No definition supplied yet.";
		} else {
			aliases = aliases.concat(this.calculatePlurals([key].concat(aliases)));
		}

		const def = {
			key: key,
			word,
			aliases: aliases,
			definition: fileContent ?? "",
			file: this.file,
			linkText: `${this.file.path}`,
			fileType: DefFileType.Atomic,
		};
		return [def];
	}
}
