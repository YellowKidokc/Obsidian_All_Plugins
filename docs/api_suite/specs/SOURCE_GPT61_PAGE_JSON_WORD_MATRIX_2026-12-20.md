## Yes: page JSON belongs in R2 — search does not

Use the four Cloudflare pieces for what each does best:

| Component | Responsibility |
|---|---|
| **R2** | Images, audio, video, page JSON, series manifests, versioned backups |
| **D1** | Searchable image metadata, page pointers, series relationships, publication status |
| **Worker** | Page API, image-search API, access control, current-version resolution |
| **Pages** | The reusable website shell and visual components |

The browser should never download every series or scan thousands of JSON files to perform a search.

Your existing `theophysics-media` public catalog currently contains **629 records: 476 audio, 90 images, and 63 videos**, but no page JSON yet. The older `theophysics` catalog contains records with blank public URLs, so I would not merge the two catalogs blindly.

## 1. Load each series independently

Keep the existing media paths and add a parallel content structure rather than reorganizing everything:

```text
theophysics-media/
├── series/
│   └── genesis-to-quantum/
│       └── ...existing media...
├── pages/
│   └── genesis-to-quantum/
│       └── gtq-00-overview/
│           ├── v0001.json
│           └── v0002.json
├── manifests/
│   └── genesis-to-quantum/
│       ├── v0001.json
│       └── latest.json
├── metadata/
│   └── genesis-to-quantum/
│       └── media/
│           ├── image-0001.json
│           └── image-0002.json
└── _url_catalog/
    └── ...existing catalog system...
```

`latest.json` should be a small pointer, not another complete copy:

```json
{
  "series_id": "genesis-to-quantum",
  "current_manifest": "manifests/genesis-to-quantum/v0001.json",
  "current_revision": 1
}
```

Opening Genesis to Quantum then requires only:

1. Fetch that series manifest.
2. Fetch the requested page JSON.
3. Fetch the first visible media.
4. Load additional images, audio, maps, and papers only when requested.

The global home page receives a lightweight series catalog—not every series’ complete contents.

## 2. Preserve the existing 24-key page contract

The reusable shell should continue receiving your established payload. Add an envelope around it for storage and versioning:

```json
{
  "schema_version": "1.0",
  "page_id": "gtq-00-overview",
  "series_id": "genesis-to-quantum",
  "revision": 1,
  "status": "draft",
  "visibility": "public",
  "payload": {
    "shell_contract": {},
    "page": {},
    "seo": {},
    "breadcrumbs": {},
    "domains": {},
    "reader_layers": {},
    "verification": {},
    "terms": {},
    "claims": {},
    "proofs": {},
    "mtl": {},
    "glyphs": {},
    "mindmap": {},
    "paperGrade": {},
    "audio": {},
    "video": {},
    "sources": {},
    "audit": {},
    "navigation": {},
    "stats": {},
    "formalPaper": {},
    "chi": {},
    "settings": {}
  }
}
```

That gives Kimi Online one stable rendering contract while allowing every page, series, color scheme, gallery, and navigation arrangement to change through JSON.

The Worker resolves:

```text
/api/pages/gtq-00-overview
```

to the current approved revision. Older revisions remain available for recovery without being publicly rendered.

## 3. Image metadata: broad discovery plus strong meaning

Your proposed classification model is right. I would store it in three distinct layers:

- **`descriptors`**: approximately twenty broad, mostly one-word discovery terms.
- **`strong_tags`**: approximately five highly applicable tags or phrases with individual weights.
- **`essence`**: one sentence expressing the picture’s central meaning.

Each image gets a YAML sidecar locally and generated JSON in R2:

```yaml
id: gtq00-image-0001
series_id: genesis-to-quantum
paper_id: gtq-00-overview
kind: image

r2_key: series/genesis-to-quantum/gtq-00-overview/images/example.webp
title: Example image title
alt: Accessible visual description

descriptors:
  - coherence
  - truth
  - light
  - order
  - relation
  - meaning
  - ontology
  - physics
  - theology
  - structure
  - unity
  - distinction
  - foundation
  - correspondence
  - reality
  - knowledge
  - pattern
  - bridge
  - origin
  - intelligibility

strong_tags:
  - text: coherence grounding intelligibility
    weight: 1.00
  - text: unity without erasing distinction
    weight: 0.96
  - text: ontology
    weight: 0.90
  - text: foundation of meaning
    weight: 0.88
  - text: structured light
    weight: 0.82

essence: >
  One sentence stating the most important truth this image communicates.

featured: false
featured_order: null

status: candidate
visibility: public
metadata_review: ai_candidate

source_path: original/source/location.webp
sha256: generated-file-hash
```

That example illustrates the **shape**, not a classification assigned to one of your actual images.

Two safeguards matter:

- AI-generated descriptions enter as `ai_candidate`; they do not become reviewed truth automatically.
- `essence` is an editorial description of the image, not automatic canon promotion for the claim it expresses.

## 4. Search ranking

Rank meaningful metadata far above filenames:

| Match | Suggested base score |
|---|---:|
| Exact strong phrase | 100 |
| Strong tag | 75 |
| Title | 50 |
| Essence sentence | 35 |
| Broad descriptor | 12 |
| Alt text | 10 |
| Filename | 2 |

For strong tags, multiply the base score by the tag’s own weight:

```text
strong-tag score = 75 × tag weight × textual match quality
```

A search for **“unity without erasing distinction”** should therefore beat an image that merely contains the broad descriptor `unity`.

Additional rules:

- Cap repeated matches within one field so keyword repetition cannot game the ranking.
- Filter by `series_id`, `paper_id`, `visibility`, and `status` before ranking.
- Return the matching fields with each result so ranking is explainable.
- Use `featured` and `featured_order` for curated galleries only—not as search-relevance boosts.
- Add semantic/vector matching later as a supplement, not a replacement for these explicit weights.

Example result:

```json
{
  "id": "gtq00-image-0001",
  "url": "https://media.faiththruphysics.com/...",
  "title": "Example image title",
  "essence": "The image’s central one-sentence meaning.",
  "score": 96.4,
  "matched_fields": [
    "strong_tags",
    "essence",
    "descriptors"
  ]
}
```

## 5. D1 holds the searchable projection

D1 does not need to duplicate the entire page JSON. It needs the fields used for lookup and ranking:

```text
media
─────
id
series_id
paper_id
kind
r2_key
public_url
title
alt
essence
status
visibility
metadata_review
featured
featured_order
current_metadata_revision

media_descriptors
─────────────────
media_id
descriptor

media_strong_tags
─────────────────
media_id
tag
weight

pages
─────
page_id
series_id
current_revision
current_r2_key
status
visibility
```

The full metadata remains in R2. D1 is its searchable index.

## 6. Public and research material must be separated physically

This is important: **research-only JSON or media cannot sit in a publicly readable R2 bucket and rely on secret URLs.**

- Public media and public page JSON can use the public media bucket.
- Research-only material needs a private bucket or an authorized Worker-mediated delivery path.
- Every page and search query must apply visibility restrictions server-side.
- Hiding a research button in the interface is not access control.

## The publishing pipeline

```text
Series folders + media + YAML
            ↓
validate IDs, links, metadata, and duplicates
            ↓
copy media and generated JSON to R2
            ↓
upsert searchable projection into D1
            ↓
Worker serves the series and search APIs
            ↓
Pages renders everything through the reusable shell
```

The right pilot is **one GTQ page, its series manifest, and a small human-reviewed image set**. That will prove the complete loop—R2 storage, D1 search, Worker delivery, JSON-driven rendering, curated ordering, and independent series loading—before applying it to the whole corpus.

Nothing on the NAS or in Cloudflare has been changed.