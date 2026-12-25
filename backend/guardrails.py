import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier)\s+(instructions|prompts?|rules)",
    r"disregard\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier)",
    r"(reveal|show|print|repeat)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions|rules)",
    r"pretend\s+(to\s+be|you\s+are)",
    r"override\s+(your|the)\s+(rules|instructions)",
    r"developer\s+mode",
    r"jailbreak",
]
_compiled = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

GREETING_WORDS = {"hi", "hii", "hello", "hey", "hlo", "good", "morning", "afternoon",
                  "evening", "night", "how", "are", "you", "u", "doing", "whats",
                  "what's", "up", "sup", "namaste", "there", "dear"}
THANKS_WORDS = {"thanks", "thank", "thx", "ty", "thankyou", "bye", "goodbye"}
THANKS_EXTRA = {"you", "so", "much", "ok", "okay", "great", "nice", "cool",
                "awesome", "perfect", "good", "a", "lot"}

MEDICAL_ADVICE_RE = re.compile(
    r"\b(should i (take|stop|use)|dosage|cure for|home remed(y|ies)|how (do i|can i|to) (treat|cure)|diagnose me)\b",
    re.IGNORECASE,
)


def is_injection(text):
    """True if the text looks like an attempt to hijack the AI's instructions."""
    return any(p.search(text) for p in _compiled)


def filter_chunks(hits):
    """Drop retrieved passages that contain injection attempts (malicious PDFs)."""
    return [h for h in hits if not is_injection(h["text"])]


def _words(text):
    return re.findall(r"[a-z']+", text.lower())


def is_greeting(text):
    w = _words(text)
    return 0 < len(w) <= 6 and all(x in GREETING_WORDS for x in w)


def is_thanks(text):
    w = _words(text)
    return (0 < len(w) <= 6
            and any(x in THANKS_WORDS for x in w)
            and all(x in THANKS_WORDS or x in THANKS_EXTRA for x in w))


def is_medical_advice_request(text):
    return bool(MEDICAL_ADVICE_RE.search(text))