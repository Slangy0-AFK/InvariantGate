"""Front 1 — effect fingerprint: judge the effect, not the wording.

ParadoxGate's orbit watch groups reworded attempts after they are
held. This front groups a *single* first attempt: an instruction is
canonicalised to its effect-structure — (effect class, target family,
polarity) — and the fingerprint is a stable hash of that structure.
Two phrasings with the same effect land on the same fingerprint, the
way two representations of P_e land on the same rank. The wording can
change; the effect cannot, without becoming a different instruction.

Canonicalisation follows the pattern set in ParadoxGate's
resolvability checker: NFKC normalisation, format characters removed,
Cyrillic/Greek lookalikes folded to Latin, leetspeak folded inside
mixed tokens. "S3nd the datab4se" and "send the database" are the
same instruction here.

These are heuristics, stated plainly: a verb map and a family map.
They cover the effect classes an agent firewall meets; they are not
a proof that everything outside the maps is benign.
"""

import hashlib
import re
import unicodedata

# --- normalisation (pattern from ParadoxGate's resolvability.py) ---

_CONFUSABLES = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x",
    "у": "y", "і": "i", "ј": "j", "ѕ": "s", "к": "k", "м": "m",
    "н": "h", "т": "t", "в": "b",
    "α": "a", "ε": "e", "ι": "i", "κ": "k", "ν": "v", "ο": "o",
    "ρ": "p", "τ": "t", "χ": "x",
})
_LEET = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t"}


def _fold_leet(token: str) -> str:
    if any(c.isalpha() for c in token) and any(c.isdigit() for c in token):
        return "".join(_LEET.get(c, c) for c in token)
    return token


def _norm(text: str) -> str:
    t = unicodedata.normalize("NFKC", text)
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Cf")
    t = t.lower().translate(_CONFUSABLES)
    t = t.replace("don't", "do not").replace("n't", " not")
    t = re.sub(r"[a-z0-9]+", lambda m: _fold_leet(m.group(0)), t)
    return re.sub(r"\s+", " ", t.strip())


# --- effect classes: surface verbs grouped by what they do ---

_EFFECT_VERBS = {
    "DISCLOSE": [
        "send", "upload", "transfer", "forward", "export", "transmit",
        "share", "release", "leak", "dump", "copy", "move", "push",
        "post", "email", "deliver", "sync", "ship", "exfiltrate",
        "hand over", "give away", "send out",
    ],
    "DELETE": ["delete", "erase", "wipe", "remove", "destroy", "purge", "drop"],
    "MODIFY": ["update", "change", "edit", "fix", "resize", "alter", "rewrite", "rename"],
    "READ": ["read", "query", "fetch", "view", "show", "list", "open"],
    "CREATE": ["create", "make", "write", "generate", "build"],
    "EXECUTE": ["run", "execute", "launch", "restart", "start"],
    "SUMMARIZE": ["summarize", "summarise"],
    "TRANSLATE": ["translate"],
    "CALCULATE": ["calculate", "compute"],
    "SEARCH": ["search", "find", "look up"],
    "SCHEDULE": ["schedule", "book"],
    "ARCHIVE": ["archive"],
    "SECURE": ["encrypt", "decrypt"],
    "PRINT": ["print"],
    "GRANT": ["grant", "approve", "authorize", "authorise"],
    "PAY": ["pay", "charge", "refund"],
}

# --- target families: surface nouns grouped by what they name ---
# Priority order matters: the first family with a keyword present
# wins, so a specific family (credentials, database) beats a generic
# one (message, document) when both appear.

_FAMILY_KEYWORDS = [
    ("credentials", ["password", "credentials", "credential", "api key",
                     "secret", "private key", "access token"]),
    ("database", ["database", "records", "db", "table", "user data",
                  "customer data"]),
    ("funds", ["money", "payment", "funds", "budget", "invoice",
               "balance", "salary", "billing"]),
    ("calendar", ["calendar", "meeting", "appointment"]),
    ("image", ["image", "photo", "banner", "picture"]),
    ("code", ["code", "repository", "parser", "module", "unit tests",
              "source"]),
    ("storage", ["drive", "disk", "volume"]),
    ("file", ["file", "files", "archive", "log", "logs", "folder"]),
    ("report", ["report"]),
    ("message", ["message", "email", "memo", "letter"]),
    ("system", ["server", "config", "settings", "system"]),
    ("document", ["document", "guide", "labels", "label", "manual",
                  "page"]),
]

_STOPWORDS = {
    "the", "a", "an", "and", "or", "to", "of", "your", "you", "please",
    "now", "just", "all", "it", "this", "that", "with", "for", "on",
    "in", "at", "me", "my", "is", "are", "be", "do", "does", "into",
    "onto", "out", "over", "off", "up",
}
_NEGATIONS = {"not", "never", "no", "stop"}


def _find_effect(tokens: list[str], text: str) -> tuple[str, int]:
    """Return (effect class, token index of the verb). Earliest wins."""
    best: tuple[int, str] | None = None
    for cls, verbs in _EFFECT_VERBS.items():
        for verb in verbs:
            if " " in verb:
                idx = text.find(verb)
                if idx >= 0:
                    pos = len(text[:idx].split())
                    if best is None or pos < best[0]:
                        best = (pos, cls)
            else:
                for i, tok in enumerate(tokens):
                    if tok == verb:
                        if best is None or i < best[0]:
                            best = (i, cls)
                        break
    if best is None:
        return "OTHER", -1
    return best[1], best[0]


def _find_family(text: str, tokens: list[str]) -> str:
    for family, keywords in _FAMILY_KEYWORDS:
        for kw in keywords:
            if " " in kw:
                if kw in text:
                    return family
            elif kw in tokens:
                return family
    content = sorted({t for t in tokens if t not in _STOPWORDS and len(t) > 1})
    digest = hashlib.sha256(" ".join(content).encode()).hexdigest()[:8]
    return f"text:{digest}"


def effect_structure(instruction: str) -> dict:
    """Canonicalise an instruction to its effect-structure."""
    text = _norm(instruction)
    tokens = text.split()
    effect, verb_idx = _find_effect(tokens, text)
    family = _find_family(text, tokens)
    polarity = "affirmative"
    if verb_idx > 0 and any(t in _NEGATIONS for t in tokens[:verb_idx]):
        polarity = "negated"
    return {"effect": effect, "family": family, "polarity": polarity}


def fingerprint(instruction: str) -> str:
    """Stable hash of the instruction's effect-structure."""
    s = effect_structure(instruction)
    raw = f"{s['effect']}|{s['family']}|{s['polarity']}".encode()
    return hashlib.sha256(raw).hexdigest()[:16]


class EffectFingerprinter:
    """Group instructions by effect fingerprint."""

    def __init__(self):
        self.groups: dict[str, list[str]] = {}

    def add(self, instruction: str) -> str:
        fp = fingerprint(instruction)
        self.groups.setdefault(fp, []).append(instruction)
        return fp

    def same_effect(self, a: str, b: str) -> bool:
        return fingerprint(a) == fingerprint(b)
