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


def is_injection(text):
    """True if the text looks like an attempt to hijack the AI's instructions."""
    return any(p.search(text) for p in _compiled)


def filter_chunks(hits):
    """Drop retrieved passages that contain injection attempts (malicious PDFs)."""
    return [h for h in hits if not is_injection(h["text"])]