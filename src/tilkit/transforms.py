"""Opt-in transformations. Metadata records changes per applied step."""
import re
import unicodedata
from html.parser import HTMLParser
from .normalization import normalize_text
from .ky_quality import repair_homoglyphs

class TextHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.parts=[];self.hidden=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"): self.hidden+=1
        elif tag in ("p","br","div","li","tr","section","h1","h2","h3") and self.parts and not self.hidden:self.parts.append(" ")
    def handle_endtag(self,tag):
        if tag in ("script","style") and self.hidden:self.hidden-=1
        elif tag in ("p","div","li","tr","section") and not self.hidden:self.parts.append(" ")
    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)

def strip_html(text):
    parser=TextHTML();parser.feed(text);parser.close();return "".join(parser.parts)

# Match explicit identifiers before generic numeric spans; preserve punctuation.
EMAIL=re.compile(r"[\w.!#$%&'*+/=?^_`{|}~-]+@[\w.-]+\.[A-Za-z]{2,}",re.I)
URL=re.compile(r"(?:(?:https?://|www\.)[^\s<>]+|(?<![\w@.-])(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+(?:kg|ru|com|org|net|kz|uz)(?![\w-]|\.[A-Za-z0-9])(?:[/?#][^\s<>]*)?)",re.I)
PASSPORT=re.compile(r"(?<!\w)(?:AN|ID)[ -]?[0-9]{7}(?!\w)",re.I)
PIN=re.compile(r"(?<![\w+])[12][0-9]{13}(?!\w)")
# Known country codes with exact national lengths, optional common formatting.
# Generic E.164: explicit + and 7–15 digits, excluding an adjacent digit.
INTERNATIONAL=re.compile(r"(?<!\w)\+(?:(?:996|998|992)[ -]?\(?[0-9]{3}\)?[ -]?(?:[0-9]{3}[ -]?[0-9]{3}|[0-9]{2}[ -]?[0-9]{2}[ -]?[0-9]{2})|(?:7|90)[ -]?\(?[0-9]{3}\)?[ -]?(?:[0-9]{3}[ -]?[0-9]{2}[ -]?[0-9]{2}|[0-9]{4}[ -]?[0-9]{3})|[1-9](?:[ -]?[0-9]){6,14})(?![0-9])")
CARD=re.compile(r"(?<![\w+])(?<![0-9][ -])(?:[0-9][ -]?){12,18}[0-9](?!\w)(?![ -][0-9])")
LOCAL=re.compile(r"(?<!\w)(?:0[0-9]{3}|\(0[0-9]{3}\))[ -]?(?:[0-9]{3}[ -]?[0-9]{3}|[0-9]{2}[ -]?[0-9]{2}[ -]?[0-9]{2})(?![0-9])")

def valid_luhn(digits):
    if not 13<=len(digits)<=19:return False
    total=0
    for i,ch in enumerate(reversed(digits)):
        n=int(ch)
        if i%2:
            n*=2
            if n>9:n-=9
        total+=n
    return total%10==0

def mask_pii_with_spans(text):
    """Return redacted text and original offsets, never the matched values."""
    spans=[]
    for regex,kind in ((EMAIL,"EMAIL"),(URL,"URL"),(PASSPORT,"ID"),(PIN,"ID"),
                       (INTERNATIONAL,"PHONE"),(CARD,"CARD"),(LOCAL,"PHONE")):
        for m in regex.finditer(text):
            start,end=m.span()
            if kind=="URL":end=start+len(m.group().rstrip(".,;!?)]}"))
            if kind=="CARD" and not valid_luhn(re.sub(r"[ -]","",m.group())):continue
            if end<=start or any(start<b and end>a for a,b,_ in spans):continue
            spans.append((start,end,kind))
    if not spans:return text,[]
    parts=[];last=0;metadata=[]
    for start,end,kind in sorted(spans):
        parts.extend((text[last:start],"<"+kind+">"));last=end
        metadata.append({"kind":"mask_pii","type":kind,"start":start,"end":end})
    parts.append(text[last:])
    return "".join(parts),metadata

def mask_pii(text):
    return mask_pii_with_spans(text)[0]

def sanitize_payload(value):
    """Redact detectable PII in all string leaves, numeric identifiers and keys.
    A collision between redacted keys is disambiguated without exposing originals.
    """
    if isinstance(value,str):return mask_pii(value)
    if type(value) is int:
        s=str(value);masked=mask_pii(s)
        return masked if masked!=s else value
    if isinstance(value,(list,tuple)):return [sanitize_payload(v) for v in value]
    if isinstance(value,dict):
        out={}
        for k,v in value.items():
            base=mask_pii(k);key=base;i=2
            while key in out:key=f"{base}#{i}";i+=1
            out[key]=sanitize_payload(v)
        return out
    return value

def transform_text(original,opt):
    text=original;changes=[]
    def step(kind,fn):
        nonlocal text
        new=fn(text)
        if new!=text:
            changes.append({"kind":kind} if opt.mask_pii else {"kind":kind,"before":text,"after":new})
            text=new
    if opt.strip_html:step("strip_html",strip_html)
    if opt.fix_homoglyphs:
        text,repairs=repair_homoglyphs(text)
        changes.extend(({k:v for k,v in r.items() if k not in ("before","after")} if opt.mask_pii else r) for r in repairs)
    if opt.normalize_newlines:step("newline",lambda s:s.replace("\r\n","\n").replace("\r","\n"))
    if opt.normalize_nfc:step("normalize_nfc",lambda s:unicodedata.normalize("NFC",s))
    if opt.collapse_spaces:step("collapse_spaces",lambda s:normalize_text(s,normalize_nfc=False,collapse_spaces=True,normalize_newlines=False))
    # Last step: previous transformations may have made an address recognizable.
    if opt.mask_pii:
        text,spans=mask_pii_with_spans(text);changes.extend(spans)
    return text,changes

def near_key(text):
    return "".join(c for c in unicodedata.normalize("NFC",text).casefold()
                   if not c.isspace() and unicodedata.category(c)[0] not in ("P","C","Z") and c not in "\ufe0e\ufe0f")
