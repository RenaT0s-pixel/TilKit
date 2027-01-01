"""Bounded RAM fast path; larger JSONL/TXT files use disk-backed SQLite."""
import json
import tempfile
from pathlib import Path
from contextlib import contextmanager
from .dataset import DatasetError, decode_error, json_record
from .processing import Session, MemorySession

# Conservative input budget (not an RSS promise): cap both bytes and count.
MEMORY_INPUT_BYTES=32*1024*1024
MEMORY_RECORDS=300_000

def _read(path,fmt,options,session,max_records,encoding):
    try:
        with path.open(encoding="utf-8-sig" if encoding=="utf-8" else encoding,newline=None) as f:
            for pos,line in enumerate(f,1):
                if session.stats["input_rows"]>=max_records:raise DatasetError(f"File exceeds {max_records} records")
                if fmt=="txt":session.add(pos,{"text":line.removesuffix("\n")},validated=True)
                else:
                    try:r=json_record(line)
                    except (ValueError,RecursionError) as exc:
                        reason=f"JSONL line {pos}: {exc}"
                        if not options.skip_invalid:raise DatasetError(reason) from exc
                        session.invalid(pos,reason)
                    else:session.add(pos,r,validated=True)
    except UnicodeDecodeError as exc:raise decode_error(exc) from exc

@contextmanager
def stream_session(path,fmt,col,options,*,max_bytes,max_records,encoding="utf-8",force_disk=False,backend="auto",retain_metadata=True):
    path=Path(path);size=path.stat().st_size
    if size>max_bytes:raise DatasetError(f"File exceeds {max_bytes} bytes")
    if encoding not in ("utf-8","utf-8-sig","cp1251"):raise DatasetError("Unsupported encoding")
    if backend not in ("auto","memory","sqlite"):raise DatasetError("Invalid backend")
    # Choose before reading. Worst-case row counts are bounded by input bytes;
    # explicit memory selection is for callers who have budgeted their RAM.
    use_memory=not force_disk and (backend=="memory" or (backend=="auto" and
        size<=MEMORY_INPUT_BYTES and min(size,max_records)<=MEMORY_RECORDS))
    if use_memory:
        with MemorySession(col,options,retain_excluded=False,retain_metadata=retain_metadata) as session:
            _read(path,fmt,options,session,max_records,encoding)
            session.process()
            yield session
        return
    with tempfile.TemporaryDirectory(prefix="tilkit-") as temp,Session(str(Path(temp)/"index.sqlite"),col,options,retain_excluded=False,retain_metadata=retain_metadata) as session:
        _read(path,fmt,options,session,max_records,encoding)
        session.process()
        yield session

def write_stream_report(file,session):
    """Stream arrays to JSON without building a full report in memory."""
    from .transforms import sanitize_payload
    sanitized=sanitize_payload if session.opt.mask_pii else lambda v:v
    file.write(json.dumps(sanitized(session.report),ensure_ascii=False)[:-1])
    for key,items in (("groups",session.groups("exact")),("near_groups",session.groups("near")),
                      ("flags",session.details("flags")),("removed",session.details("removed")),
                      ("invalid",session.details("invalid"))):
        file.write(",\n"+json.dumps(key)+":[")
        sep=""
        for item in items:
            file.write(sep+json.dumps(sanitized(item),ensure_ascii=False,separators=(",",":")));sep=",\n"
        file.write("]")
    file.write("}\n")
