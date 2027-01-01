"""Command line interface using the same core as API and Studio."""
import argparse
import json
import sys
import os
import secrets
import stat
from pathlib import Path
from contextlib import ExitStack, contextmanager
from . import __version__
from .dataset import load_dataset,process_dataset,export_dataset,report_bytes,DatasetError,DEFAULT_EXPORT_MODE,resolve_export_mode,write_export,MAX_BYTES,MAX_RECORDS
from .models import Options
from .dictionary import lookup,load_dictionary,dictionary_info
from .streaming import stream_session,write_stream_report

def _check_outputs(paths,input_path,overwrite):
    resolved=[Path(p).resolve() for p in paths if p]
    if len(resolved)!=len(set(resolved)):raise DatasetError("Output paths must be distinct")
    if Path(input_path).resolve() in resolved:raise DatasetError("Refusing to overwrite input")
    if not overwrite and any(p.exists() for p in resolved):raise DatasetError("Output exists; use --overwrite explicitly")

@contextmanager
def _staged(paths,overwrite):
    """Stage all outputs in their target directories; failed processing leaves inputs intact."""
    temp=[]
    try:
        for path in paths:
            if not path:temp.append(None);continue
            target=Path(path)
            # Create with normal open() mode (0666 subject to process umask).
            # Reserve a random name atomically, without modifying global umask.
            while True:
                filename=target.parent/(".tilkit-"+secrets.token_hex(12))
                try:fd=os.open(filename,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o666)
                except FileExistsError:continue
                os.close(fd);temp.append(filename)
                if overwrite and target.exists():os.chmod(filename,stat.S_IMODE(target.stat().st_mode))
                break
        yield temp
        for t,p in zip(temp,paths):
            if t is None:continue
            if overwrite:os.replace(t,p)
            else:
                os.link(t,p)
                t.unlink()
    finally:
        for t in temp:
            if t is not None:t.unlink(missing_ok=True)

def _compare(s):
    if s is None or s.strip().lower()=="auto":return None
    return () if s.strip().lower()=="none" else tuple(x.strip() for x in s.split(","))

def _positive(v):
    n=int(v)
    if n<=0:raise argparse.ArgumentTypeError("must be positive")
    return n

def _common(p):
    p.add_argument("input")
    p.add_argument("--text-column",default="text")
    p.add_argument("--delimiter",choices=[",",";","\t","auto"],default=",")
    p.add_argument("--encoding",choices=["utf-8","utf-8-sig","cp1251"],default="utf-8")
    p.add_argument("--max-bytes",type=_positive,default=1024**3,help="JSONL/TXT stream limit (default 1 GiB)")
    p.add_argument("--backend",choices=["auto","memory","sqlite"],default="auto",help="JSONL/TXT processing backend")
    p.add_argument("--max-records",type=_positive,default=10_000_000)
    p.add_argument("--no-nfc",action="store_true")
    p.add_argument("--no-collapse-spaces",action="store_true")
    p.add_argument("--no-normalize-newlines",action="store_true")
    for flag in ("drop-empty","drop-duplicates","drop-conflicting-duplicates","fix-homoglyphs","skip-invalid","strip-html","mask-pii","near-duplicates"):
        p.add_argument("--"+flag,action="store_true")
    p.add_argument("--compare-fields",help="auto (omit), comma-separated fields, or none")
    p.add_argument("--infer-identifier-fields",action="store_true",help="Opt in to ignoring suggested identifier fields (may discard useful metadata)")
    p.add_argument("--language-filter",choices=["ky","ru","kk","uz","en","other","uncertain"],help="Experimental language heuristic; uncertain kept by default")
    p.add_argument("--language-filter-strict",action="store_true",help="Experimental: also exclude uncertain records not matching the filter")
    for flag in ("min-chars","max-chars","min-words"):p.add_argument("--"+flag,type=int)
    p.add_argument("--report")
    p.add_argument("--overwrite",action="store_true")

def _options(a):
    return Options(normalize_nfc=not a.no_nfc,collapse_spaces=not a.no_collapse_spaces,
        drop_empty=a.drop_empty,drop_duplicates=a.drop_duplicates,drop_conflicting_duplicates=a.drop_conflicting_duplicates,
        compare_fields=_compare(a.compare_fields),infer_identifier_fields=a.infer_identifier_fields,fix_homoglyphs=a.fix_homoglyphs,skip_invalid=a.skip_invalid,
        language_filter=a.language_filter,language_filter_strict=a.language_filter_strict,strip_html=a.strip_html,mask_pii=a.mask_pii,
        min_chars=a.min_chars,max_chars=a.max_chars,min_words=a.min_words,near_duplicates=a.near_duplicates,normalize_newlines=not a.no_normalize_newlines)

def _split(args,rows,report,fields,targets):
    from .split import parse_ratios,iter_partitions,split_summary
    ratios=parse_ratios(args.ratios);counts=[0,0,0]
    with ExitStack() as stack:
        files=[stack.enter_context(p.open("w",encoding="utf-8",newline="")) for p in targets]
        for idx,row in iter_partitions(rows,report,ratios,args.seed):
            counts[idx]+=1
            write_export(files[idx],[row],report,fields,"jsonl",export_mode=args.export_mode,keep_original_pii=args.keep_original_pii)
    summary=split_summary(counts,ratios,args.seed)
    for warning in summary["warnings"]:
        print(f"TilKit: split {warning['partition']} differs by {warning['deviation_pp']:+.2f} percentage points",file=sys.stderr)
    return summary

def _run(args):
    opt=_options(args)
    if opt.language_filter:print("TilKit: experimental language filter; verify excluded records before use.",file=sys.stderr)
    fmt=Path(args.input).suffix.lower().lstrip(".")
    export_mode=getattr(args,"export_mode",None)
    keep_pii=getattr(args,"keep_original_pii",False)
    if args.cmd in ("clean","split"):
        chosen=resolve_export_mode({"settings":{"mask_pii":opt.mask_pii}},export_mode,getattr(args,"normalized_only",False),keep_pii)
        if opt.mask_pii and chosen!="clean":print("TilKit: WARNING: original text with PII may remain in output; do not share it.",file=sys.stderr)
    if args.cmd=="split":
        base=Path(args.output_dir);base.mkdir(parents=True,exist_ok=True)
        paths=[str(base/(part+".jsonl")) for part in ("train","val","test")]+[args.report]
    else:paths=[getattr(args,"output",None),args.report]
    _check_outputs(paths,args.input,args.overwrite)
    with _staged(paths,args.overwrite) as staged:
        if fmt in ("txt","jsonl"):
            with stream_session(args.input,fmt,args.text_column,opt,max_bytes=args.max_bytes,max_records=args.max_records,encoding=args.encoding,backend=args.backend,retain_metadata=not (args.cmd=="clean" and chosen=="clean")) as session:
                report=session.report
                if args.cmd=="split":report["split"]=_split(args,session.rows(),report,list(session.fields),staged[:3])
                elif args.cmd=="clean":
                    suffix=Path(args.output).suffix.lower().lstrip(".")
                    with staged[0].open("w",encoding="utf-8-sig" if args.bom and suffix=="csv" else "utf-8",newline="") as f:
                        write_export(f,session.rows(),report,list(session.fields),suffix,export_mode=export_mode,normalized_only=args.normalized_only,spreadsheet_safe=args.spreadsheet_safe,keep_original_pii=keep_pii)
                if staged[-1]:
                    with staged[-1].open("w",encoding="utf-8") as f:write_stream_report(f,session)
        else:
            dataset=load_dataset(args.input,delimiter=args.delimiter,encoding=args.encoding,skip_invalid=opt.skip_invalid,text_column=args.text_column,max_bytes=min(args.max_bytes,MAX_BYTES),max_records=min(args.max_records,MAX_RECORDS))
            res=process_dataset(dataset,args.text_column,opt);report=res.report
            if args.cmd=="split":report["split"]=_split(args,res.rows,report,dataset.fields,staged[:3])
            elif args.cmd=="clean":staged[0].write_bytes(export_dataset(res,Path(args.output).suffix,export_mode=export_mode,normalized_only=args.normalized_only,spreadsheet_safe=args.spreadsheet_safe,bom=args.bom,keep_original_pii=keep_pii))
            if staged[-1]:staged[-1].write_bytes(report_bytes(res))
    if report.get("protected_by_field"):
        print("TilKit: protected duplicates; see protected_by_field and differing_fields in report.",file=sys.stderr)
    return report

def main(argv=None):
    parser=argparse.ArgumentParser(prog="tilkit",description="Local multilingual text preparation")
    parser.add_argument("--version",action="version",version=f"TilKit {__version__}")
    cmds=parser.add_subparsers(dest="cmd",required=True)
    for cmd in ("clean","audit","split"):
        p=cmds.add_parser(cmd);_common(p)
        if cmd in ("clean","split"):p.add_argument("--export-mode",choices=["annotated","clean"],default=None)
        if cmd in ("clean","split"):p.add_argument("--keep-original-pii",action="store_true",help="Danger: allow originals in annotated output when masking is active")
        if cmd=="clean":
            p.add_argument("--output",required=True)
            p.add_argument("--spreadsheet-safe",action="store_true")
            p.add_argument("--bom","--utf-8-sig",action="store_true")
            p.add_argument("--normalized-only",action="store_true",help="Deprecated: use --export-mode clean or annotated")
        elif cmd=="split":
            p.add_argument("--output-dir",required=True)
            p.add_argument("--ratios",default="0.8,0.1,0.1")
            p.add_argument("--seed",type=int,default=42)
    sub=cmds.add_parser("dictionary").add_subparsers(dest="dictionary_cmd",required=True)
    for action in ("lookup","info"):
        p=sub.add_parser(action);p.add_argument("--file")
        if action=="lookup":
            p.add_argument("query");p.add_argument("--language",choices=["auto","ky","ru","en"],default="auto");p.add_argument("--category",default="")
    args=parser.parse_args(argv)
    try:
        if args.cmd=="dictionary":
            entries=load_dictionary(Path(args.file).read_bytes()) if args.file else None
            if args.dictionary_cmd=="lookup":
                from .dictionary import search_dictionary
                data=search_dictionary(args.query,args.language,entries=entries,category=args.category,limit=50)["entries"]
            else:data=dictionary_info(entries)
        else:data=_run(args)
        from .transforms import sanitize_payload
        if args.cmd!="dictionary" and args.mask_pii:data=sanitize_payload(data)
        print(json.dumps(data,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,OSError) as exc:
        message=str(exc)
        if getattr(args,"mask_pii",False):
            from .transforms import mask_pii
            message=mask_pii(message)
        print(f"TilKit: {message}",file=sys.stderr);return 2

if __name__=="__main__":raise SystemExit(main())
