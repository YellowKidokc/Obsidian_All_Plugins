"""Local classification functions extracted from the sources in README.md."""
import fnmatch, hashlib, os, pathlib, re
from pathlib import Path
from typing import Any

NAMED = re.compile(r"^[A-Z]{3}__[A-Z]{3}__[a-z0-9_]+__\d{8}__[A-Z]{2}$")

ROMAN = re.compile(r"^[ivx]+[a-z]?$")

def _rx(word: str) -> re.Pattern:
    w = re.escape(word.lower()).replace(r"\ ", r"[\s_\-]+")
    return re.compile(rf"\b{w}\b" if len(word) <= 4 else rf"\b{w}")

def _match(table: list[dict], name: str, title: str, body: str,
           folder: str = "") -> tuple[str, str, float] | None:
    """Name beats title beats folder beats body. In name/title/folder the first rule wins (rule
    order = priority); in the body the rule mentioned most often wins, with at least 3 mentions."""
    for where, text, weight in (("name", name, 0.35), ("title", title, 0.25), ("folder", folder, 0.20)):
        for rule in table:
            for w in rule["words"]:
                if _rx(w).search(text):
                    return rule["code"], f"{rule['code']} ← '{w}' in {where}", weight
    if body:
        counts = {r["code"]: sum(len(_rx(w).findall(body)) for w in r["words"]) for r in table}
        code, n = max(counts.items(), key=lambda kv: kv[1])
        if n >= 3:
            return code, f"{code} ← mentioned {n}× in text", 0.12
    return None

def _clean(text: str) -> str:
    text = re.sub(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]", lambda m: m.group(2) or m.group(1), text)
    text = text.replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

def _words(stem: str, title: str, rules: dict) -> tuple[str, list[str]]:
    why, s = [], _clean(stem)
    lead = ""
    for sr in rules["series"]:
        m = re.match(sr["pattern"], stem.lower().replace(" - ", "_"))
        if m:
            n = m.group(1)
            x = m.group(2) if m.lastindex and m.lastindex >= 2 else ""
            lead = sr["as"].replace("{n}", f"{int(n):02d}").replace("{x}", x or "")
            s = _clean(stem.lower().replace(" - ", "_")[m.end():])
            why.append(f"order kept: {lead}")
            break
    drop = set(rules["drop_words"])
    words = [w for w in s.split() if w not in drop and len(w) > 1 and not ROMAN.match(w)]
    if len(words) < 2 and title:
        words = [w for w in _clean(title).split() if w not in drop and len(w) > 1][:rules["max_words"]]
        why.append("words from title")
    words = words[:rules["max_words"]]
    out = "_".join(([lead] if lead else []) + words) or "untitled"
    return out, why

JUNK_NAMES = {
    "desktop.ini", "thumbs.db", ".ds_store", ".gitkeep",
}

JUNK_EXTENSIONS = {".lnk", ".tmp", ".bak", ".swp"}

def flag_file(path: Path, size: int) -> list[str]:
    """Check a file for problems. Returns list of flag strings."""
    flags = []
    name_lower = path.name.lower()

    if size == 0:
        flags.append("EMPTY")
    if name_lower in JUNK_NAMES:
        flags.append("JUNK_NAME")
    if path.suffix.lower() in JUNK_EXTENSIONS:
        flags.append("JUNK_EXT")
    if path.name.startswith("."):
        flags.append("HIDDEN")
    if path.suffix == "" and not path.name.startswith("."):
        flags.append("NO_EXTENSION")
    if len(path.name) > 200:
        flags.append("NAME_TOO_LONG")
    # Corrupt/garbled names (mostly non-ascii control chars)
    if any(ord(c) < 32 for c in path.name):
        flags.append("CORRUPT_NAME")

    return flags

def flat_name(rel):  # R7
    s = re.sub(r'[<>:"/\\|?*]+', "_", rel.replace(os.sep, "__"))
    if len(s) > 150:
        root, ext = os.path.splitext(s); s = root[:130] + "_" + hashlib.sha1(rel.encode()).hexdigest()[:8] + ext
    return s

DOMAIN_RULES = {
    'THEOPHYSICS': {
        'code': 'TP',
        'keywords': ['theophysics', 'master equation', 'coherence', 'decoherence',
                     'chi field', 'logos', 'axiom', 'isomorphism', 'grace operator',
                     'entropy', 'moral conservation', 'noether', 'lagrangian',
                     'trinity', 'christological', 'lowe coherence', 'ten laws',
                     'cross-domain', 'theological', 'scripture', 'genesis',
                     'quantum theology', 'faith', 'prayer', 'gospel', 'biblical',
                     'jesus', 'christ', 'spirit', 'holy', 'church', 'sermon',
                     'worship', 'salvation', 'resurrection', 'prophecy', 'revelation'],
        'extensions': [],
    },
    'DATA_TRADING': {
        'code': 'DT',
        'keywords': ['spy', 'theta', 'options', 'trading', 'stock', 'portfolio',
                     'puts', 'calls', 'strike', 'expiration', 'premium', 'delta',
                     'vix', 'bull', 'bear', 'forex', 'crypto', 'bitcoin', 'ethereum',
                     'candlestick', 'chart', 'technical analysis', 'earnings'],
        'extensions': [],
    },
    'BUSINESS': {
        'code': 'BZ',
        'keywords': ['revenue', 'profit', 'marketing', 'sales', 'customer',
                     'startup', 'business plan', 'roi', 'kpi', 'budget',
                     'invoice', 'contract', 'proposal', 'client', 'vendor',
                     'supply chain', 'ecommerce', 'shopify', 'amazon', 'seo',
                     'affiliate', 'dropship', 'wholesale', 'retail'],
        'extensions': [],
    },
    'DEVELOPMENT': {
        'code': 'DV',
        'keywords': ['function', 'class', 'import', 'return', 'variable',
                     'api', 'endpoint', 'database', 'server', 'docker',
                     'kubernetes', 'git', 'deploy', 'react', 'python',
                     'javascript', 'typescript', 'node', 'npm', 'pip',
                     'cloudflare', 'worker', 'electron', 'fastapi', 'flask',
                     'postgres', 'sqlite', 'mongodb', 'redis'],
        'extensions': {'.py', '.js', '.ts', '.jsx', '.tsx', '.rs', '.go',
                      '.java', '.c', '.cpp', '.h', '.css', '.html', '.sql',
                      '.dockerfile', '.lean'},
    },
    'INFRASTRUCTURE': {
        'code': 'IF',
        'keywords': ['proxmox', 'synology', 'nas', 'homelab', 'bios', 'nvme',
                     'ssd', 'raid', 'backup', 'cloudflare tunnel', 'dns',
                     'firewall', 'network', 'router', 'switch', 'vlan',
                     'pfsense', 'virtualization', 'vm', 'container'],
        'extensions': [],
    },
    'AI_ML': {
        'code': 'AI',
        'keywords': ['model', 'training', 'inference', 'transformer', 'llm',
                     'neural', 'embedding', 'vector', 'prompt', 'fine-tune',
                     'dataset', 'classification', 'nlp', 'gpt', 'claude',
                     'gemini', 'ollama', 'huggingface', 'tensor', 'pytorch',
                     'rag', 'agent', 'langchain'],
        'extensions': {'.gguf', '.safetensors', '.onnx'},
    },
    'MEDIA': {
        'code': 'MD',
        'keywords': ['podcast', 'video', 'audio', 'recording', 'stream',
                     'youtube', 'tts', 'transcript', 'subtitle', 'render',
                     'edit', 'premiere', 'davinci', 'obs', 'thumbnail'],
        'extensions': {'.mp4', '.mkv', '.avi', '.mov', '.mp3', '.wav',
                      '.flac', '.ogg', '.m4a', '.srt', '.vtt'},
    },
    'DOCUMENTS': {
        'code': 'DC',
        'keywords': ['report', 'memo', 'letter', 'template', 'form',
                     'application', 'resume', 'cover letter', 'manual',
                     'guide', 'handbook', 'policy', 'procedure'],
        'extensions': {'.pdf', '.docx', '.doc', '.pptx', '.ppt',
                      '.xlsx', '.xls', '.odt'},
    },
    'IMAGES': {
        'code': 'IM',
        'keywords': ['photo', 'screenshot', 'diagram', 'chart', 'logo',
                     'icon', 'wallpaper', 'banner', 'infographic'],
        'extensions': {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp',
                      '.svg', '.ico', '.tiff', '.psd', '.ai'},
    },
    'PERSONAL': {
        'code': 'PR',
        'keywords': ['journal', 'diary', 'personal', 'family', 'health',
                     'medical', 'insurance', 'tax', 'receipt', 'bill',
                     'bank', 'mortgage', 'rent', 'utility'],
        'extensions': [],
    },
}

def classify_by_keywords(keywords: list, ext: str) -> dict:
    """Rule-based classification using keyword matching against domain rules."""
    scores = {}
    ext = ext.lower()

    for domain, rules in DOMAIN_RULES.items():
        score = 0
        matched = []

        # Extension match (strong signal)
        if rules.get('extensions') and ext in rules['extensions']:
            score += 30
            matched.append(f'ext:{ext}')

        # Keyword matching
        kw_texts = [k['keyword'].lower() for k in keywords]
        full_text = ' '.join(kw_texts)

        for rule_kw in rules['keywords']:
            rule_kw_lower = rule_kw.lower()
            # Exact keyword match
            if rule_kw_lower in kw_texts:
                score += 15
                matched.append(rule_kw)
            # Substring in any keyword
            elif any(rule_kw_lower in kw for kw in kw_texts):
                score += 8
                matched.append(f'~{rule_kw}')
            # Substring in full text
            elif rule_kw_lower in full_text:
                score += 4
                matched.append(f'≈{rule_kw}')

        if score > 0:
            scores[domain] = {
                'score': min(score, 100),
                'code': rules['code'],
                'matched': matched[:5],
            }

    if not scores:
        return {
            'domain': 'UNCATEGORIZED',
            'code': 'UC',
            'confidence': 0,
            'matched': [],
            'all_scores': {},
        }

    best = max(scores.items(), key=lambda x: x[1]['score'])
    return {
        'domain': best[0],
        'code': best[1]['code'],
        'confidence': best[1]['score'],
        'matched': best[1]['matched'],
        'all_scores': {k: v['score'] for k, v in sorted(scores.items(), key=lambda x: -x[1]['score'])},
    }

def _patterns(rule: dict[str, Any]) -> list[str]:
    raw = rule.get("match", "*")
    if isinstance(raw, str):
        return [raw]
    return list(raw)

def matches(rule: dict[str, Any], path: pathlib.Path) -> bool:
    return any(fnmatch.fnmatch(path.name, pat) for pat in _patterns(rule))
