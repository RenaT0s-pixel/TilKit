"""Unicode diagnostics on original codepoint offsets."""
import unicodedata
import re
from .ky_quality import WORD, token_scripts, token_homoglyph_flags, missing_special_flags, language_quality, is_brand_suffix, token_total, sentence_parts, classify_total
from functools import lru_cache
# Build once from the running Python Unicode database, preserving all categories.
def _control_pattern():
    ranges=[];start=last=None
    for i in range(0x110000):
        c=chr(i)
        if (unicodedata.category(c) in {"Cc","Cf","Cs"} and c not in "\t\r\n") or c=="\ufffd":
            if last is not None and i==last+1:last=i;continue
            if start is not None:ranges.append((start,last))
            start=last=i
    if start is not None:ranges.append((start,last))
    return re.compile("["+ "".join(re.escape(chr(a))+(("-"+re.escape(chr(b))) if b!=a else "") for a,b in ranges)+"]")
CONTROL_RE=_control_pattern()


def _emoji(c):
    v=ord(c)
    return 0x1f000<=v<=0x1faff or 0x2600<=v<=0x27ff or c in "❤♀♂"

def _valid_join(text,i):
    c=text[i]
    if i==0 or i==len(text)-1:return False
    left=i-1
    while left>=0 and (text[left] in "\ufe0e\ufe0f" or 0x1f3fb<=ord(text[left])<=0x1f3ff):left-=1
    right=i+1
    if left<0:return False
    a,b=text[left],text[right]
    if c=="\u200d":
        return _emoji(a) and _emoji(b)
    if c=="\u200c":
        # Indic virama + letter; Arabic-family joining scripts. Conservative
        # contextual check, not a full Unicode Joining_Type implementation.
        return (unicodedata.combining(a)==9 and b.isalpha()) or (
            a.isalpha() and b.isalpha() and
            any(s in unicodedata.name(a,"") and s in unicodedata.name(b,"") for s in ("ARABIC","SYRIAC","NKO","MANDAIC")))
    return False

@lru_cache(maxsize=65536)
def _token_flags(word):
    scripts=token_scripts(word);flags=[]
    if "Cyrillic" in scripts and ("Latin" in scripts or "Greek" in scripts):
        flags.append({"kind":"mixed_script","start":0,"end":len(word),"severity":"info" if is_brand_suffix(word) else "warning"})
    return tuple(flags)+token_homoglyph_flags(word)

def _fragment(text):
    flags=[];tokens=[]
    for m in WORD.finditer(text):
        word=m.group();tokens.append(word.casefold())
        for f in _token_flags(word):
            flags.append({**f,"start":f["start"]+m.start(),"end":f["end"]+m.start()})
    return tuple(flags),token_total(tokens),tuple(tokens)

_cached_fragment=lru_cache(maxsize=16384)(_fragment)

def analyze_audit(text,*,cache=True):
    if not isinstance(text,str):raise TypeError("text must be a string")
    flags=[];totals=[];tokens=[]
    # Control flags always use the original full text (joiner context).
    for match in CONTROL_RE.finditer(text):
        i=match.start();ch=match.group()
        if ch=="\ufffd":flags.append({"kind":"replacement_character","start":i,"end":i+1,"codepoint":"U+FFFD","severity":"warning"})
        elif not _valid_join(text,i):
            flags.append({"kind":"control_or_invisible","start":i,"end":i+1,"codepoint":f"U+{ord(ch):04X}","severity":"warning"})
    for offset,part in sentence_parts(text):
        fs,total,ts=(_cached_fragment(part) if cache and len(part)<=512 else _fragment(part))
        totals.append(total);tokens.extend(ts)
        flags.extend({**f,"start":f["start"]+offset,"end":f["end"]+offset} for f in fs)
    lang,score=classify_total(text,totals)
    flags.extend(missing_special_flags(text,lang,tokens))
    if flags:flags.sort(key=lambda x:(x["start"],x["end"],x["kind"]))
    return flags,lang,score

def audit_text(text):
    return analyze_audit(text)[0]
