"""Shared processing semantics with RAM and batched disk index backends."""
import copy
import hashlib
import json
import re
import sqlite3
import uuid
import unicodedata
from dataclasses import asdict
from functools import lru_cache
from collections import Counter, defaultdict
from . import __version__
from .dataset import DatasetError, _validate_json
from .audit import analyze_audit
from .transforms import transform_text, near_key

def dump(v): return json.dumps(v,ensure_ascii=False,allow_nan=False,separators=(",",":"))
def digest(s): return hashlib.sha256(s.encode("utf-8")).digest()
def canonical(v): return json.dumps(v,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":"))

key_digest=digest

# Semantic columns are never inferred away, even when they contain integers
# or UUIDs (class IDs, translation labels and provenance can be meaningful).
CONTENT_FIELDS={"text","ky","ru","kk","uz","en","translation","translations","label","labels",
                "category","categories","class","class_id","label_id","category_id","sentiment",
                "source","sources","provenance","license","url","author","source_url","source_id",
                "target","prompt","completion","answer","input","output","tags","title","body",
                "content","valid","invalid","paid","fluid","tag","score","rating","age","date","timestamp",
                "amount","price","count","year","month","day","value","sourceid","sourceurl","classid","labelid","categoryid"}
ID_NAMES={"id","_id","uuid","guid","index","row","row_id"}
def escape_path(name):
    return name.replace("\\","\\\\").replace(".","\\.")

def flatten(row,prefix=""):
    for k,v in row.items():
        path=prefix+escape_path(k)
        if isinstance(v,dict) and v:yield from flatten(v,path+".")
        else:yield path,v

def content_path(name):
    return name.casefold().rsplit(".",1)[-1] in CONTENT_FIELDS

def identifier_name(name):
    n=name.casefold()
    return not content_path(name) and n in ID_NAMES

def identifier_candidate_name(name):
    n=name.casefold().rsplit(".",1)[-1]
    original=name.rsplit(".",1)[-1]
    return not content_path(name) and (("." in name and n in ID_NAMES) or n.endswith("_id") or (len(original)>2 and original.endswith(("Id","ID")) and not original.isupper()))

def different_fields(base,current):
    a=json.loads(base);b=json.loads(current)
    return sorted(k for k in a.keys()|b.keys() if k not in a or k not in b or canonical(a[k])!=canonical(b[k]))

def typed_identifier_value(v):
    if type(v) is int:return True
    if not isinstance(v,str):return False
    if not re.fullmatch(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",v):return False
    try:uuid.UUID(v);return True
    except ValueError:return False

def identifier_key(v):
    # Preserve type distinctions and normalize equivalent UUID case.
    if type(v) is int:return b"i"+str(v).encode("ascii")
    if isinstance(v,str):
        if typed_identifier_value(v):return b"u"+uuid.UUID(v).bytes
        return b"s"+key_digest(v)
    return b"j"+key_digest(canonical(v))

@lru_cache(maxsize=8192)
def analyze(original,options):
    flags,lang,score=analyze_audit(original,cache=not options.mask_pii)
    normal,changes=transform_text(original,options)
    return normal,flags,lang,score,changes

class BaseSession:
    """One algorithm for validation, comparable fields, filtering and grouping."""
    backend="abstract"
    retain_excluded=True
    retain_metadata=True
    def __init__(self,col,options):
        if not isinstance(col,str) or not col:raise DatasetError("Invalid text column")
        self.col=col;self.opt=options
        self.fields={};self.paths={};self.present=Counter();self.non_identifier=set();self.integer_seq={};self.uuid_only=set();self.physical_lines={};self.protected_fields=Counter()
        self.stats=Counter();self.report={}
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def invalid(self,pos,reason,physical_line=None):
        self.stats["input_rows"]+=1;self.stats["invalid_rows"]+=1
        self.detail("invalid",pos,{"row":pos,"physical_line":physical_line if physical_line is not None else pos,"reason":reason})
    def add(self,pos,row,*,validated=False,physical_line=None):
        if physical_line is not None and physical_line!=pos:self.physical_lines[pos]=physical_line
        if not isinstance(row,dict) or not all(isinstance(k,str) for k in row) or not isinstance(row.get(self.col),str):
            found=", ".join(map(str,row.keys())) if isinstance(row,dict) else "—"
            reason=f"Record {pos}: field {self.col!r} is missing or not a string. Found columns: {found}"
            if not self.opt.skip_invalid:raise DatasetError(reason)
            self.invalid(pos,reason,physical_line);return
        try:
            if not validated:_validate_json(row)
            self.store_raw(pos,row)
        except (ValueError,TypeError,RecursionError) as exc:
            if not self.opt.skip_invalid:raise DatasetError(f"Record {pos}: invalid JSON value") from exc
            self.invalid(pos,"Invalid JSON value",physical_line);return
        self.stats["input_rows"]+=1;self.stats["processed_rows"]+=1
        for k in row:self.fields[k]=None
        for k,v in flatten(row):
            self.paths[k]=None
            if self.opt.compare_fields is not None:continue
            if k==escape_path(self.col) or content_path(k) or k in self.non_identifier:continue
            named=identifier_name(k) or identifier_candidate_name(k)
            if v is None:continue
            if not named:
                if type(v) is int:
                    if k in self.uuid_only:self.non_identifier.add(k);continue
                    seq=self.integer_seq.setdefault(k,[None,0,0])
                    if seq[0] is not None:
                        seq[1]+=v>seq[0];seq[2]+=v<seq[0]
                    seq[0]=v
                elif typed_identifier_value(v):
                    if k in self.integer_seq:self.non_identifier.add(k);continue
                    self.uuid_only.add(k)
                else:self.non_identifier.add(k);continue
            self.present[k]+=1
            self.remember_id(k,identifier_key(v))
    def compare_plan(self):
        n=self.stats["processed_rows"];ignored=[];warnings=[];candidates=[]
        if self.opt.compare_fields is None:
            unique=self.id_counts()
            for k in self.paths:
                if k==escape_path(self.col) or content_path(k):continue
                named=identifier_name(k)
                count=unique.get(k,0)
                seq=self.integer_seq.get(k)
                # All rows present; UUIDs must be distinct, integers at least
                # 90% unique and strictly increasing/decreasing across >=90% transitions.
                inferred=n>=100 and self.present[k]==n and k not in self.non_identifier and (
                    (k in self.uuid_only and count==n) or
                    (seq is not None and count*10>=n*9 and max(seq[1:])*10>=(n-1)*9))
                candidate=identifier_candidate_name(k) or inferred
                if not named and candidate:candidates.append(k)
                if named or (candidate and self.opt.infer_identifier_fields):
                    ignored.append(k)
                    collisions=self.present[k]-count
                    if collisions:
                        warnings.append({"kind":"identifier_collision","field":k,
                            "duplicate_occurrences":collisions,"non_null_values":self.present[k],"unique_values":count})
            compare=[k for k in self.paths if k!=escape_path(self.col) and k not in ignored]
        else:
            compare=[k for k in self.opt.compare_fields if k!=self.col]
            # Named explicit root fields (whole object) or nested paths.
            unknown=set(compare)-set(self.fields)-set(self.paths)
            # paths are collected even when explicit fields requested (see add).
            if unknown and n:raise DatasetError("Unknown compare_fields: "+", ".join(sorted(unknown)))
        self.release_ids()
        return compare,ignored,warnings,candidates
    def process(self):
        compare,ignored,warnings,candidates=self.compare_plan()
        name="_tilkit";i=2
        while any(k==name or k.startswith(name+".") for k in self.fields):
            name=f"_tilkit_{i}";i+=1
        self.metadata_field=name
        opt=self.opt;st=self.stats
        flat_compare=all(k in self.fields for k in compare)
        for pos,r in self.raw_rows():
            original=r[self.col]
            normal,base_flags,lang,score,changes=(analyze(original,opt) if len(original)<=512 and not opt.mask_pii else analyze.__wrapped__(original,opt))
            flags=[dict(f) for f in base_flags]
            changes=[dict(c) for c in changes]
            empty=not any(not c.isspace() and unicodedata.category(c)!="Cf" for c in normal)
            if empty:flags.append({"kind":"empty_text","start":0,"end":len(original),"severity":"warning"})
            st["empty_rows"]+=empty;st["changed_rows"]+=original!=normal
            st["uncertain_language_rows"]+=lang=="uncertain"
            reason=None
            if opt.drop_empty and empty:reason="empty"
            elif opt.language_filter and lang!=opt.language_filter and (lang!="uncertain" or opt.language_filter_strict):reason="language"
            elif opt.min_chars is not None and len(normal)<opt.min_chars:reason="min_chars"
            elif opt.max_chars is not None and len(normal)>opt.max_chars:reason="max_chars"
            elif opt.min_words is not None and len(normal.split())<opt.min_words:reason="min_words"
            if compare:
                values=r if flat_compare else dict(flatten(r))
                if not flat_compare and opt.compare_fields is not None:values.update(r)
                signature=canonical({k:values[k] for k in compare if k in values})
            else:signature="{}"
            dup,conflict,differing=self.group("exact",normal,pos,signature) if reason is None and not empty else (None,False,[])
            near,_,_=self.group("near",near_key(normal),pos) if opt.near_duplicates and reason is None and not empty else (None,False,[])
            if conflict:flags.append({"kind":"duplicate_metadata_differs","start":0,"end":len(original),"severity":"warning"})
            protected=bool(opt.drop_duplicates and dup is not None and conflict and not opt.drop_conflicting_duplicates)
            if reason is None and opt.drop_duplicates and dup is not None and not protected:reason="duplicate"
            if protected:self.protected_fields.update(differing)
            st["protected_duplicates"]+=protected;st["duplicate_candidates"]+=dup is not None
            st["flagged_rows"]+=bool(flags);st["removed_rows"]+=reason is not None;st["output_rows"]+=reason is None
            if reason is None and opt.language_filter and lang=="uncertain":st["uncertain_language_preserved"]+=1
            if self.retain_excluded or reason is None:
                if self.retain_metadata:
                    meta={"row":pos,"physical_line":self.physical_lines.get(pos,pos),"normalized":normal,"changed":original!=normal,"flags":flags,"language":lang,
                          "ky_score":score,"changes":changes,"duplicate_of":dup,"near_duplicate_of":near,
                          "protected":protected,"differing_fields":differing,"excluded":reason is not None}
                else:
                    # Clean-only CLI export needs only the normalized text and
                    # inclusion decision. All audit/group/report details still
                    # go through the same processing logic above and below.
                    meta={"normalized":normal,"excluded":reason is not None}
                self.store_processed(pos,{**r,name:meta})
            if flags:self.detail("flags",pos,{"row":pos,"physical_line":self.physical_lines.get(pos,pos),"flags":flags})
            if reason:self.detail("removed",pos,{"row":pos,"physical_line":self.physical_lines.get(pos,pos),"duplicate_of":dup,"reason":reason,"differing_fields":differing})
        self.finish()
        st["duplicate_groups"]=self.group_count("exact")
        st["near_duplicate_groups"]=self.group_count("near")
        names="input_rows processed_rows invalid_rows changed_rows flagged_rows empty_rows duplicate_groups duplicate_candidates near_duplicate_groups protected_duplicates removed_rows output_rows uncertain_language_rows uncertain_language_preserved".split()
        self.report={"schema_version":"3","tilkit_version":__version__,**{k:st[k] for k in names},
                     "settings":asdict(opt),"text_column":self.col,"metadata_field":name,
                     "compare_fields_used":compare,"ignored_identifier_fields":ignored,
                     "identifier_warnings":warnings,"identifier_candidates":candidates,"protected_by_field":dict(self.protected_fields),"processing_backend":self.backend,
                     "language_filter_status":"experimental" if opt.language_filter else "not_requested"}

class MemorySession(BaseSession):
    """RAM backend for bounded small inputs. No sqlite connection is created."""
    backend="memory"
    def __init__(self,col,options,*,retain_excluded=True,retain_metadata=True):
        super().__init__(col,options)
        self.retain_excluded=retain_excluded
        self.retain_metadata=retain_metadata
        self._raw=[];self._ids=defaultdict(set);self._processed=[];self._details=defaultdict(list)
        self._keys={"exact":{},"near":{}}
    def store_raw(self,pos,row):self._raw.append((pos,copy.deepcopy(row) if self.retain_excluded else row))
    def raw_rows(self):
        if any(self._raw[i][0]>self._raw[i+1][0] for i in range(len(self._raw)-1)):
            self._raw.sort(key=lambda x:x[0])
        for i,item in enumerate(self._raw):
            self._raw[i]=None
            yield item
    def remember_id(self,k,v):self._ids[k].add(v)
    def id_counts(self):return {k:len(v) for k,v in self._ids.items()}
    def release_ids(self):self._ids.clear()
    def store_processed(self,pos,row):self._processed.append(row)
    def detail(self,kind,pos,data):self._details[kind].append(data)
    def details(self,kind):return iter(sorted(self._details[kind],key=lambda x:x["row"])) if kind=="invalid" else iter(self._details[kind])
    def rows(self):return iter(self._processed)
    def finish(self):self._raw.clear()
    def group(self,kind,key,pos,signature="{}"):
        if not key.strip():return None,False,[]
        h=key_digest(key);groups=self._keys[kind]
        g=groups.get(h)
        if g is None:
            # positions allocated on second occurrence, variant map only if needed.
            groups[h]=[pos,signature,None,False,None]
            return None,False,[]
        first,base,positions,diff,variants=g
        if positions is None:g[2]=[first,pos]
        else:positions.append(pos)
        conflict=signature!=base
        if conflict:g[3]=True
        if kind=="exact":
            if not conflict:return first,False,[]
            if variants is None:g[4]={signature:pos}
            elif signature in variants:return variants[signature],False,[]
            else:variants[signature]=pos
        return first,conflict,different_fields(base,signature) if conflict else []
    def group_count(self,kind):return sum(g[2] is not None for g in self._keys[kind].values())
    def groups(self,kind):
        for first,base,positions,diff,variants in self._keys[kind].values():
            if positions is not None:
                yield {"first":first,"rows":positions,**({"different_metadata":diff} if kind=="exact" else {})}

class Session(BaseSession):
    """Disk SQLite backend: batch writes in one transaction; index lookups immediate."""
    backend="sqlite"
    BATCH=2048
    def __init__(self,path,col,options,*,retain_excluded=True,retain_metadata=True):
        super().__init__(col,options)
        self.retain_excluded=retain_excluded
        self.retain_metadata=retain_metadata
        self.db=sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA cache_size=-65536;
        CREATE TABLE raw(row INTEGER PRIMARY KEY, data TEXT);
        CREATE TABLE uniq(field TEXT, value BLOB, PRIMARY KEY(field,value)) WITHOUT ROWID;
        CREATE TABLE processed(row INTEGER PRIMARY KEY, data TEXT);
        CREATE TABLE detail(kind TEXT, row INTEGER, data TEXT, PRIMARY KEY(kind,row)) WITHOUT ROWID;
        CREATE TABLE keys(kind TEXT, hash BLOB, first INTEGER, signature BLOB, count INTEGER, different INTEGER, PRIMARY KEY(kind,hash)) WITHOUT ROWID;
        CREATE TABLE members(kind TEXT, hash BLOB, row INTEGER, PRIMARY KEY(kind,hash,row)) WITHOUT ROWID;
        CREATE TABLE variants(hash BLOB, signature BLOB, first INTEGER, PRIMARY KEY(hash,signature)) WITHOUT ROWID;
        """)
        self._buffers={}
        self.db.execute("BEGIN")
    def __exit__(self,*args):self.db.close()
    def queue(self,sql,row):
        b=self._buffers.setdefault(sql,[]);b.append(row)
        if len(b)>=self.BATCH:self.db.executemany(sql,b);b.clear()
    def flush(self):
        for sql,b in self._buffers.items():
            if b:self.db.executemany(sql,b);b.clear()
    def store_raw(self,pos,row):self.queue("INSERT INTO raw VALUES(?,?)",(pos,dump(row)))
    def raw_rows(self):
        self.flush()
        for pos,data in self.db.execute("SELECT row,data FROM raw ORDER BY row"):yield pos,json.loads(data)
    def remember_id(self,k,v):self.queue("INSERT OR IGNORE INTO uniq VALUES(?,?)",(k,v))
    def id_counts(self):
        self.flush()
        return dict(self.db.execute("SELECT field,count(*) FROM uniq GROUP BY field"))
    def release_ids(self):
        self.flush();self.db.execute("DROP TABLE uniq")
    def store_processed(self,pos,row):self.queue("INSERT INTO processed VALUES(?,?)",(pos,dump(row)))
    def detail(self,kind,pos,data):self.queue("INSERT INTO detail VALUES(?,?,?)",(kind,pos,dump(data)))
    def group(self,kind,key,pos,signature="{}"):
        if not key.strip():return None,False,[]
        h=key_digest(key)
        # One B-tree write on the common unique-key path; first signatures
        # already live in keys, so variants need only conflicting signatures.
        created=self.db.execute("INSERT OR IGNORE INTO keys VALUES(?,?,?,?,1,0)",(kind,h,pos,signature))
        if created.rowcount:return None,False,[]
        old=self.db.execute("SELECT first,signature,count FROM keys WHERE kind=? AND hash=?",(kind,h)).fetchone()
        first,base,count=old;conflict=signature!=base
        self.db.execute("UPDATE keys SET count=count+1,different=max(different,?) WHERE kind=? AND hash=?",(int(conflict),kind,h))
        if count==1:self.queue("INSERT INTO members VALUES(?,?,?)",(kind,h,first))
        self.queue("INSERT INTO members VALUES(?,?,?)",(kind,h,pos))
        if kind=="exact":
            if not conflict:return first,False,[]
            variant=self.db.execute("SELECT first FROM variants WHERE hash=? AND signature=?",(h,signature)).fetchone()
            if variant:return variant[0],False,[]
            self.db.execute("INSERT INTO variants VALUES(?,?,?)",(h,signature,pos))
        return first,conflict,different_fields(base,signature) if conflict else []
    def finish(self):self.flush();self.db.commit()
    def group_count(self,kind):
        return self.db.execute("SELECT count(*) FROM keys WHERE kind=? AND count>1",(kind,)).fetchone()[0]
    def rows(self):
        for (data,) in self.db.execute("SELECT data FROM processed ORDER BY row"):yield json.loads(data)
    def details(self,kind):
        for (data,) in self.db.execute("SELECT data FROM detail WHERE kind=? ORDER BY row",(kind,)):yield json.loads(data)
    def groups(self,kind):
        for h,first,diff in self.db.execute("SELECT hash,first,different FROM keys WHERE kind=? AND count>1 ORDER BY first",(kind,)):
            rows=[pos for (pos,) in self.db.execute("SELECT row FROM members WHERE kind=? AND hash=? ORDER BY row",(kind,h))]
            yield {"first":first,"rows":rows,**({"different_metadata":bool(diff)} if kind=="exact" else {})}
