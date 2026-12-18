# Atlas plugin collection

Start with a copied vault on desktop. Note Definitions declares Obsidian 1.13.6 or newer. Extract the four plugin folders directly into .obsidian/plugins, reload Obsidian and enable each desired plugin in Community plugins. Back up existing plugin directories before upgrades. Keep these local builds of Note Definitions and Concept Dashboard to retain the integration.

1. Open Definition Atlas and create a Term/Definition with an assigned ID. Edit its label, plain_meaning, aliases and tags in the note. The default folder is definitions. For earlier terms, move the original into that folder and set the property def-type to atomic. Do not duplicate the note.
2. In Note Definitions use the definitions folder. Refresh definitions after changes. Hover an ordinary word or use Go to definition. Use Atlas for explicit [[def:term]] links, internal links, external links and typed relations. Keep ambiguous aliases listed in context_needed.
3. Add the same tag to a paper and the term, then run Concept Dashboard's Generate dashboard for tag. Check the Atlas definitions section. Keep personal writing outside generated markers. The output directory defaults to _Dashboards.
4. Auto Link Title is optional. It contacts websites when URLs are pasted. Disable it for sensitive links.

No DeepSeek or database credentials are required for the local workflow. For optional Python features see the included python/README.md. The desktop UI, advanced NLP models and live network integrations still require verification.
