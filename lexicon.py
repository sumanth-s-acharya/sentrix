"""
lexicon.py
Hand-crafted sentiment lexicon with polarity scores.
Score range: -1.0 (very negative) to +1.0 (very positive)

Sources of inspiration: SentiWordNet, AFINN, Bing Liu Opinion Lexicon
Built from scratch — no external dependencies.
"""

# ── Positive words ─────────────────────────────────────────────────────────
POSITIVE: dict[str, float] = {
    # Strong positive
    "outstanding": 0.9, "exceptional": 0.9, "phenomenal": 0.9, "extraordinary": 0.9,
    "superb": 0.85, "magnificent": 0.85, "brilliant": 0.85, "flawless": 0.85,
    "perfect": 0.85, "spectacular": 0.85, "incredible": 0.8, "unbelievable": 0.8,
    "fantastic": 0.8, "wonderful": 0.8, "marvelous": 0.8, "excellent": 0.8,
    "amazing": 0.8, "awesome": 0.75, "impressive": 0.75, "remarkable": 0.75,
    "fabulous": 0.75, "terrific": 0.75, "splendid": 0.75, "glorious": 0.75,
    "stellar": 0.75, "sublime": 0.8,

    # Moderate positive
    "great": 0.7, "good": 0.6, "nice": 0.55, "lovely": 0.65, "delightful": 0.7,
    "pleasant": 0.6, "enjoyable": 0.65, "satisfying": 0.65, "rewarding": 0.6,
    "charming": 0.6, "appealing": 0.55, "attractive": 0.55, "elegant": 0.6,
    "stylish": 0.55, "polished": 0.6, "refined": 0.6, "sophisticated": 0.6,
    "beautiful": 0.65, "pretty": 0.55, "stunning": 0.75, "gorgeous": 0.75,

    # Quality & reliability
    "reliable": 0.65, "dependable": 0.65, "sturdy": 0.6, "durable": 0.65,
    "robust": 0.6, "solid": 0.6, "quality": 0.6, "premium": 0.65,
    "well-made": 0.7, "well-built": 0.7, "well-designed": 0.7, "crafted": 0.55,
    "precise": 0.6, "accurate": 0.6, "consistent": 0.55, "stable": 0.55,

    # Value
    "affordable": 0.6, "reasonable": 0.55, "value": 0.5, "bargain": 0.65,
    "economical": 0.55, "competitive": 0.5, "worth": 0.5, "worthwhile": 0.65,

    # Speed & convenience
    "fast": 0.55, "quick": 0.55, "swift": 0.55, "speedy": 0.55, "efficient": 0.6,
    "convenient": 0.6, "easy": 0.55, "simple": 0.5, "intuitive": 0.65,
    "seamless": 0.7, "smooth": 0.6, "effortless": 0.65,

    # Service
    "helpful": 0.65, "responsive": 0.65, "professional": 0.65, "friendly": 0.6,
    "courteous": 0.6, "attentive": 0.65, "supportive": 0.6, "knowledgeable": 0.6,
    "prompt": 0.6, "thorough": 0.6,

    # Mild positive
    "fine": 0.3, "okay": 0.2, "ok": 0.2, "acceptable": 0.3, "decent": 0.4,
    "adequate": 0.3, "sufficient": 0.3, "functional": 0.35, "usable": 0.3,
    "working": 0.3, "works": 0.3,

    # Outcome words
    "love": 0.8, "loved": 0.8, "enjoy": 0.7, "enjoyed": 0.7, "recommend": 0.75,
    "recommended": 0.75, "impressed": 0.7, "satisfied": 0.65, "thrilled": 0.8,
    "delighted": 0.75, "happy": 0.7, "pleased": 0.65, "glad": 0.6,
    "exceeded": 0.7, "exceeded expectations": 0.85, "exceeded my expectations": 0.85,
}

# ── Negative words ─────────────────────────────────────────────────────────
NEGATIVE: dict[str, float] = {
    # Strong negative
    "terrible": -0.9, "horrible": -0.9, "dreadful": -0.9, "atrocious": -0.9,
    "awful": -0.85, "appalling": -0.85, "abysmal": -0.85, "horrendous": -0.9,
    "catastrophic": -0.9, "disastrous": -0.9, "deplorable": -0.85,
    "disgraceful": -0.85, "outrageous": -0.8,

    # Moderate negative
    "bad": -0.7, "poor": -0.65, "inferior": -0.7, "substandard": -0.7,
    "mediocre": -0.5, "disappointing": -0.7, "disappointed": -0.7,
    "unsatisfactory": -0.7, "inadequate": -0.6, "unacceptable": -0.75,
    "frustrating": -0.7, "frustrated": -0.65, "annoying": -0.65, "annoyed": -0.6,
    "irritating": -0.65, "troublesome": -0.6, "problematic": -0.6,

    # Quality issues
    "broken": -0.8, "defective": -0.8, "faulty": -0.8, "damaged": -0.75,
    "flimsy": -0.7, "cheap": -0.6, "shoddy": -0.75, "fragile": -0.55,
    "unreliable": -0.75, "inconsistent": -0.55, "unstable": -0.6,
    "inaccurate": -0.65, "incorrect": -0.6, "wrong": -0.6,

    # Value
    "overpriced": -0.7, "expensive": -0.5, "costly": -0.45, "ripoff": -0.85,
    "rip-off": -0.85, "waste": -0.75, "worthless": -0.85, "useless": -0.8,

    # Speed & convenience
    "slow": -0.55, "delayed": -0.65, "late": -0.5, "sluggish": -0.6,
    "complicated": -0.55, "confusing": -0.6, "difficult": -0.5, "complex": -0.4,
    "cumbersome": -0.6, "clunky": -0.6,

    # Service
    "unhelpful": -0.7, "unresponsive": -0.75, "rude": -0.8, "unprofessional": -0.75,
    "incompetent": -0.8, "negligent": -0.75, "ignored": -0.7, "useless": -0.8,

    # Outcome words
    "hate": -0.85, "hated": -0.85, "regret": -0.7, "regretted": -0.7,
    "avoid": -0.65, "returning": -0.6, "return": -0.5, "refund": -0.6,
    "disappointed": -0.7, "dissatisfied": -0.75, "unhappy": -0.7,
    "misled": -0.75, "deceived": -0.8, "lied": -0.8,

    # Mild negative
    "meh": -0.3, "underwhelming": -0.55, "lacking": -0.5, "missing": -0.4,
    "limited": -0.35, "overrated": -0.65, "hyped": -0.3,
}

# ── Intensifiers (multiply score) ──────────────────────────────────────────
INTENSIFIERS: dict[str, float] = {
    "very": 1.4, "really": 1.35, "extremely": 1.6, "absolutely": 1.5,
    "incredibly": 1.5, "remarkably": 1.4, "exceptionally": 1.5,
    "particularly": 1.2, "especially": 1.2, "so": 1.25, "such": 1.2,
    "completely": 1.4, "totally": 1.35, "utterly": 1.5, "highly": 1.3,
    "deeply": 1.3, "truly": 1.3, "genuinely": 1.2, "quite": 1.15,
    "pretty": 1.1, "rather": 1.1, "fairly": 1.05,
}

# ── Diminishers (multiply score) ──────────────────────────────────────────
DIMINISHERS: dict[str, float] = {
    "somewhat": 0.6, "slightly": 0.5, "a bit": 0.6, "a little": 0.55,
    "kind of": 0.6, "sort of": 0.6, "barely": 0.4, "hardly": 0.35,
    "marginally": 0.5, "mildly": 0.55, "moderately": 0.65,
}

# ── Negations ──────────────────────────────────────────────────────────────
NEGATIONS: set[str] = {
    "not", "no", "never", "neither", "nor", "nothing", "nowhere",
    "none", "nobody", "cannot", "can't", "won't", "don't", "doesn't",
    "didn't", "isn't", "aren't", "wasn't", "weren't", "hadn't",
    "hasn't", "haven't", "shouldn't", "wouldn't", "couldn't",
    "without", "lack", "lacks", "lacking", "failed", "fails", "fail",
}

# ── Aspect keyword mapping ─────────────────────────────────────────────────
ASPECT_KEYWORDS: dict[str, list[str]] = {
    "quality": [
        "quality", "build", "material", "construction", "craftsmanship",
        "durability", "durable", "sturdy", "solid", "well-made", "well-built",
        "finish", "finish quality", "feels", "feel", "texture", "weight",
        "premium", "cheap", "flimsy", "fragile", "sturdy", "robust",
    ],
    "value": [
        "price", "cost", "value", "worth", "money", "expensive", "cheap",
        "affordable", "overpriced", "bargain", "deal", "budget", "pricey",
        "inexpensive", "economical", "reasonable", "fair", "steep",
    ],
    "service": [
        "service", "support", "customer", "staff", "representative", "rep",
        "team", "agent", "helpful", "response", "respond", "contact",
        "communication", "communication", "follow-up", "resolve", "resolved",
        "return", "refund", "warranty", "exchange",
    ],
    "delivery": [
        "delivery", "shipping", "ship", "shipped", "arrived", "arrive",
        "arrival", "package", "packaging", "box", "courier", "dispatch",
        "fast", "slow", "late", "early", "on time", "tracking",
    ],
}
