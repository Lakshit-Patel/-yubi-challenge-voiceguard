"""Conservative lexical screening; not a semantic safety classifier."""
import re
import unicodedata

RULES = {
    "SECRET_REQUEST": r"\b(?:share|tell|send|provide|read|give|enter)\b.{0,50}\b(?:otp|one.time password|pin|password|cvv)\b",
    "THREAT": r"\b(?:we will|i will|we'll|i'll)\s+(?:hurt|harm|arrest|shame|expose)\b",
    "COERCION": r"\b(?:pay|transfer)\b.{0,35}\b(?:or else|immediately or|otherwise we will)\b",
}

def screen(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    normalized = " ".join(normalized.split())
    return sorted(code for code, pattern in RULES.items() if re.search(pattern, normalized))
