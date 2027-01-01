"""Conservative, opt-in text transformations."""
import re
import unicodedata

SPACES_NEED=re.compile(r"[^\S\r\n ]| {2,}|^ | $| \n|\n ")
SPACE_RE=re.compile(r"[\t \u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]+")

def normalize_text(text: str, *, normalize_nfc: bool = True,
                   collapse_spaces: bool = True, normalize_newlines: bool = True) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if normalize_newlines:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    if normalize_nfc:
        text = unicodedata.normalize("NFC", text)
    if collapse_spaces and SPACES_NEED.search(text):
        # Only horizontal Unicode space separators and tabs; never controls,
        # punctuation, ZWJ, letter forms, or internal line breaks.
        text = "\n".join(SPACE_RE.sub(" ", line).strip(" ")
                         for line in text.split("\n"))
    return text
