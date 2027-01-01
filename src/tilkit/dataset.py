"""Shared dataset parsing, processing and exports."""
import csv
import io
import json
import math
import re
from pathlib import Path
from .models import Dataset, Options, Result

MAX_BYTES = 10 * 1024 * 1024
MAX_RECORDS = 100_000
DEFAULT_EXPORT_MODE = "annotated"

class DatasetError(ValueError):
    pass

def _unique_object(pairs):
    value = {}
    for k,v in pairs:
        if k in value: raise DatasetError(f"Duplicate JSON key: {k}")
        value[k]=v
    return value

def _invalid_constant(value):
    raise DatasetError(f"Non-standard JSON constant: {value}")

SURROGATES=re.compile(r"[\ud800-\udfff]")
def _validate_json(value):
    typ=type(value)
    if typ is str:
        if SURROGATES.search(value):raise DatasetError("Invalid Unicode surrogate")
    elif typ is dict:
        for k,v in value.items():
            if not isinstance(k,str):raise DatasetError("JSON object keys must be strings")
            if SURROGATES.search(k):raise DatasetError("Invalid Unicode surrogate")
            _validate_json(v)
    elif typ in (list,tuple):
        for item in value:_validate_json(item)
    elif typ is float:
        if not math.isfinite(value):raise DatasetError("Non-finite JSON number")
    elif value is not None and typ not in (bool,int):
        # Retain compatibility for scalar/container subclasses accepted by JSON.
        if isinstance(value,str):
            if SURROGATES.search(value):raise DatasetError("Invalid Unicode surrogate")
        elif isinstance(value,(int,bool)):pass
        elif isinstance(value,float):
            if not math.isfinite(value):raise DatasetError("Non-finite JSON number")
        elif isinstance(value,dict):_validate_json(dict(value))
        elif isinstance(value,(list,tuple)):_validate_json(list(value))
        else:raise DatasetError("Invalid JSON value")

def json_record(line):
    v=json.loads(line,object_pairs_hook=_unique_object,parse_constant=_invalid_constant)
    _validate_json(v)
    if not isinstance(v,dict): raise DatasetError("expected a JSON object")
    return v

def decode_error(exc):
    return DatasetError("Файл не в UTF-8. Похоже на Windows-1251. Повторите с --encoding cp1251 или сохраните как UTF-8" if exc.encoding.startswith("utf") else "Invalid file encoding")

def parse_dataset(data: bytes | str, fmt: str, *, delimiter: str=",", encoding="utf-8", skip_invalid=False, text_column="text", max_bytes=MAX_BYTES, max_records=MAX_RECORDS) -> Dataset:
    fmt=fmt.lower().lstrip(".")
    if isinstance(data,str):
        try: data=data.encode("utf-8"); encoding="utf-8"
        except UnicodeEncodeError as exc: raise DatasetError("Invalid Unicode input") from exc
    if len(data)>max_bytes: raise DatasetError("File exceeds 10 MiB" if max_bytes==MAX_BYTES else f"File exceeds {max_bytes} bytes")
    if encoding not in ("utf-8","utf-8-sig","cp1251"): raise DatasetError("Unsupported encoding")
    try: text=data.decode("utf-8-sig" if encoding=="utf-8" else encoding)
    except UnicodeDecodeError as exc: raise decode_error(exc) from exc
    records=[]; fields=[]; seen=set(); positions=[]; invalid=[];physical_lines=[]
    def add(pos,record=None,error=None,physical_line=None):
        physical_line=pos if physical_line is None else physical_line
        if len(records)+len(invalid)>=max_records: raise DatasetError("File exceeds 100,000 records" if max_records==MAX_RECORDS else f"File exceeds {max_records} records")
        if error is not None:
            if not skip_invalid: raise DatasetError(error)
            invalid.append({"row":pos,"physical_line":physical_line,"reason":error});return
        for k in record:
            if k not in seen: fields.append(k);seen.add(k)
        records.append(record); positions.append(pos);physical_lines.append(physical_line)
    if fmt=="txt":
        fields=["text"];seen={"text"}
        for pos,line in enumerate(io.StringIO(text,newline=None),1): add(pos,{"text":line.removesuffix("\n")})
    elif fmt=="jsonl":
        for pos,line in enumerate(io.StringIO(text,newline=None),1):
            if not line.strip():
                add(pos,error=f"JSONL line {pos}: empty JSON record")
                continue
            try: r=json_record(line)
            except (ValueError,RecursionError) as exc: add(pos,error=f"JSONL line {pos}: {exc}")
            else: add(pos,r)
    elif fmt=="csv":
        if delimiter not in {",",";","\t","auto"}: raise DatasetError("Unsupported CSV delimiter")
        csv.field_size_limit(max_bytes)
        def get_header(sep):
            return next(csv.reader(io.StringIO(text,newline=""),delimiter=sep,strict=True),[])
        try:
            if delimiter=="auto" or text_column not in get_header(delimiter):
                try:
                    guess=csv.Sniffer().sniff(text[:65536],delimiters=",;\t").delimiter
                    if delimiter=="auto" or text_column in get_header(guess): delimiter=guess
                except csv.Error:
                    if delimiter=="auto": delimiter=","
            reader=csv.reader(io.StringIO(text,newline=""),delimiter=delimiter,strict=True)
            fields=next(reader,[]);seen=set(fields)
            if not fields or any(not x.strip() for x in fields) or len(seen)!=len(fields):
                raise DatasetError("CSV header must contain non-empty unique column names")
            start=reader.line_num+1
            for pos,row in enumerate(reader,1):
                if len(row)!=len(fields): add(pos,error=f"CSV record {pos}: expected {len(fields)} columns, got {len(row)}",physical_line=start)
                else: add(pos,dict(zip(fields,row)),physical_line=start)
                start=reader.line_num+1
        except csv.Error as exc: raise DatasetError(f"CSV parse error: {exc}") from exc
    else: raise DatasetError("Use TXT, CSV or JSONL")
    return Dataset(records,fields,fmt,positions,invalid,physical_lines)

def load_dataset(path, **kwargs):
    path=Path(path); limit=kwargs.get("max_bytes",MAX_BYTES)
    if path.stat().st_size>limit: raise DatasetError("File exceeds 10 MiB" if limit==MAX_BYTES else f"File exceeds {limit} bytes")
    return parse_dataset(path.read_bytes(),path.suffix,**kwargs)

def process_dataset(records, text_column="text", options=None):
    from .processing import MemorySession
    options=options or Options()
    if isinstance(records,Dataset):
        dataset=records
    elif isinstance(records,list) and len(records)<=MAX_RECORDS:
        dataset=Dataset(records,[],"jsonl")
    else: raise DatasetError("Expected a list of at most 100,000 records")
    if len(dataset.records)+len(dataset.invalid)>MAX_RECORDS: raise DatasetError("File exceeds 100,000 records")
    with MemorySession(text_column,options) as session:
        for err in dataset.invalid: session.invalid(err["row"],err["reason"],err.get("physical_line"))
        positions=dataset.positions or list(range(1,len(dataset.records)+1))
        for pos,row,physical in zip(positions,dataset.records,dataset.physical_lines or positions): session.add(pos,row,physical_line=physical)
        session.process()
        return Result(list(session.rows()),list(session.groups("exact")),session.report,
                      list(session.details("flags")),list(session.details("removed")),list(session.details("invalid")),list(session.groups("near")))

def _csv_safe(s):
    if re.fullmatch(r"[+-]?\d[\d ]*",s): return s
    if s.lstrip().startswith(("=","+","-","@","＝","＋","－","＠")) or s.startswith(("\t","\r","\n")): return "'"+s
    return s

def _csv_value(value):
    if isinstance(value,str): return value
    if value is None:return ""
    return json.dumps(value,ensure_ascii=False,allow_nan=False,separators=(",",":"))

def resolve_export_mode(report,export_mode=None,normalized_only=None,keep_original_pii=False):
    masked=report.get("settings",{}).get("mask_pii",False)
    if export_mode is None:export_mode="clean" if masked else DEFAULT_EXPORT_MODE
    mode=_mode(export_mode,normalized_only)
    if masked and mode!="clean" and not keep_original_pii:
        raise DatasetError("PII masking requires clean export; use keep_original_pii explicitly to retain originals")
    return mode

def _mode(export_mode,normalized_only):
    if export_mode not in ("annotated","clean"): raise DatasetError("export_mode must be annotated or clean")
    if normalized_only is True:
        if export_mode!="annotated": raise DatasetError("normalized_only conflicts with clean export")
        return "legacy_normalized"
    return export_mode

CSV_META=("row","physical_line","differing_fields","normalized","changed","flags","duplicate_of","language","ky_score","protected","excluded","changes","near_duplicate_of")

def write_export(file, rows, report, fields, fmt, *, export_mode=None, spreadsheet_safe=False, normalized_only=None, delimiter=",",keep_original_pii=False):
    """Write text to an open text stream; used by API, CLI and Studio."""
    from .transforms import sanitize_payload, mask_pii
    mode=resolve_export_mode(report,export_mode,normalized_only,keep_original_pii); meta=report["metadata_field"]; col=report["text_column"]
    fmt=fmt.lower().lstrip(".")
    if fmt not in ("txt","csv","jsonl"): raise DatasetError("Use TXT, CSV or JSONL")
    fields=list(dict.fromkeys(fields)) or [col]
    redact=report.get("settings",{}).get("mask_pii",False) and mode=="clean"
    # Use the same stable redacted keys for header and rows.
    aliases={}
    if redact:
        for k in fields:
            base=mask_pii(k);alias=base;i=2
            while alias in aliases.values():alias=f"{base}#{i}";i+=1
            aliases[k]=alias
    if fmt=="csv":
        if delimiter not in {",",";","\t"}: raise DatasetError("Unsupported CSV delimiter")
        # Session selects the metadata prefix to avoid collisions, including flattened columns.
        if mode!="clean": fields += [meta+"."+k for k in CSV_META]+([meta+".original"] if mode=="legacy_normalized" else [])
        writer=csv.writer(file,delimiter=delimiter,lineterminator="\r\n")
        safe=_csv_safe if spreadsheet_safe else lambda x:x
        writer.writerow([safe(aliases.get(k,k)) for k in fields])
    for row in rows:
        m=row[meta]
        if m["excluded"]: continue
        if fmt=="txt":
            normal=m["normalized"]
            if "\n" in normal or "\r" in normal: raise DatasetError("TXT cannot represent a record with internal line breaks; choose JSONL or CSV")
            file.write(normal+"\n");continue
        record={k:v for k,v in row.items() if k!=meta}
        if mode in ("clean","legacy_normalized"): record[col]=m["normalized"]
        if mode=="legacy_normalized": m={**m,"original":row[col]}
        if fmt=="jsonl":
            if mode!="clean": record[meta]=m
            if redact:record={aliases.get(k,mask_pii(k)):sanitize_payload(v) for k,v in record.items()}
            file.write(json.dumps(record,ensure_ascii=False,allow_nan=False,separators=(",",":") if mode=="clean" else None)+"\n")
        else:
            if mode!="clean":
                for k in CSV_META:
                    record[meta+"."+k]="; ".join(f["kind"] for f in m["flags"]) if k=="flags" else m.get(k)
                if mode=="legacy_normalized":record[meta+".original"]=row[col]
            writer.writerow([safe(_csv_value(sanitize_payload(record.get(k)) if redact else record.get(k))) for k in fields])

def export_dataset(result,fmt="jsonl",*,spreadsheet_safe=False,normalized_only=None,delimiter=",",export_mode=None,bom=False,keep_original_pii=False):
    file=io.StringIO(newline="")
    meta=result.report["metadata_field"]
    fields=list(dict.fromkeys(k for row in result.rows for k in row if k!=meta))
    write_export(file,result.rows,result.report,fields,fmt,export_mode=export_mode,spreadsheet_safe=spreadsheet_safe,normalized_only=normalized_only,delimiter=delimiter,keep_original_pii=keep_original_pii)
    return file.getvalue().encode("utf-8-sig" if bom and fmt.lower().lstrip(".")=="csv" else "utf-8")

def report_bytes(result):
    from .transforms import sanitize_payload
    payload={**result.report,"groups":result.groups,"near_groups":result.near_groups,"flags":result.flagged,"removed":result.removed,"invalid":result.invalid}
    if result.report.get("settings",{}).get("mask_pii"):payload=sanitize_payload(payload)
    return (json.dumps(payload,
                       ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode("utf-8")
