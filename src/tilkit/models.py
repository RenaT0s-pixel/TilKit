from dataclasses import dataclass, field, fields

@dataclass(frozen=True)
class Options:
    normalize_nfc: bool = True
    collapse_spaces: bool = True
    drop_empty: bool = False
    drop_duplicates: bool = False
    drop_conflicting_duplicates: bool = False
    compare_fields: tuple[str, ...] | None = None
    infer_identifier_fields: bool = False
    fix_homoglyphs: bool = False
    language_filter: str | None = None
    language_filter_strict: bool = False
    skip_invalid: bool = False
    strip_html: bool = False
    mask_pii: bool = False
    min_chars: int | None = None
    max_chars: int | None = None
    min_words: int | None = None
    near_duplicates: bool = False
    normalize_newlines: bool = True

    def __post_init__(self):
        for f in fields(self):
            v = getattr(self, f.name)
            if f.type is bool and type(v) is not bool:
                raise ValueError(f"{f.name}: expected boolean")
        cf = self.compare_fields
        if cf is not None:
            if not isinstance(cf, (list, tuple)) or any(not isinstance(x, str) or not x.strip() for x in cf):
                raise ValueError("compare_fields: expected list of field names or null")
            object.__setattr__(self, "compare_fields", tuple(dict.fromkeys(cf)))
        if self.language_filter is not None and self.language_filter not in ("ky", "ru", "kk", "uz", "en", "other", "uncertain"):
            raise ValueError("language_filter: expected ky, ru, kk, uz, en, other or uncertain")
        for key in ("min_chars", "max_chars", "min_words"):
            v = getattr(self, key)
            if v is not None and (type(v) is not int or v < 0):
                raise ValueError(f"{key}: expected non-negative integer or null")
        if self.min_chars is not None and self.max_chars is not None and self.min_chars > self.max_chars:
            raise ValueError("min_chars cannot exceed max_chars")

    @classmethod
    def from_mapping(cls, settings):
        if not isinstance(settings, dict):
            raise ValueError("Invalid options")
        known = {f.name for f in fields(cls)}
        unknown = set(settings) - known
        if unknown:
            raise ValueError(f"Неизвестная настройка: {', '.join(sorted(unknown))}. Допустимые: {', '.join(sorted(known))}")
        return cls(**settings)

@dataclass
class Dataset:
    records: list[dict]
    fields: list[str]
    format: str
    # Positions are one-based logical input record numbers; physical_lines tracks source lines separately.
    positions: list[int] = field(default_factory=list)
    invalid: list[dict] = field(default_factory=list)
    physical_lines: list[int] = field(default_factory=list)

@dataclass
class Result:
    rows: list[dict]
    groups: list[dict]
    report: dict
    flagged: list[dict] = field(default_factory=list)
    removed: list[dict] = field(default_factory=list)
    invalid: list[dict] = field(default_factory=list)
    near_groups: list[dict] = field(default_factory=list)

    @property
    def output_rows(self) -> list[dict]:
        return [r for r in self.rows if not r[self.report["metadata_field"]]["excluded"]]
