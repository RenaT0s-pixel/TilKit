# Architecture

One Python processing pipeline: dataset.py handles input and streaming-compatible
export; processing.BaseSession handles record validation, global identifier
inference, SHA-256 duplicate indexes, transformations, language/Unicode
diagnostics, exclusion and report counts. API/Studio use MemorySession. CLI JSONL/TXT use MemorySession for inputs
within the 32 MiB / 300,000-row eligibility bounds; larger input uses Session
with a temporary disk-backed SQLite database. Both share BaseSession. The disk
backend batches independent inserts and uses a transaction, while text/key
lookups remain ordered. Counts and flags remain common. CLI stages outputs; report arrays are emitted incrementally
from the index. A single duplicate group's row IDs are materialized during report
serialization, not all groups together.

normalization.py, audit.py, ky_quality.py and transforms.py are shared by CLI/API/
Studio. The browser submits configuration and input, then renders returned
results; it does not implement independent text-processing algorithms.
Dictionary loading is separate: immutable CLDR source rows, local override CSV
author draft CSV, and separate Kaikki definition CSV are merged in memory. The latter preserves one sense per row and blank missing-language values.

CLI and Studio use DEFAULT_EXPORT_MODE from dataset.py. JSONL and CSV preserve
metadata in annotated mode; clean mode replaces selected text, omits only
generated metadata, retains original other columns. Reports contain row numbers,
flags and reasons, not complete text. Annotation metadata retains original
data and change details; never share annotated PII expecting anonymization.

Studio limit 10 MiB / 100k records. CLI TXT/JSONL limits configurable; CLI CSV
remains bounded. Studio is loopback only and has no persistent upload storage.
In disk mode, the CLI temporary DB stores raw records while running and is removed upon normal
cleanup; use a disk-backed temp directory with suitable access controls/free
space. Invalid records abort unless skip_invalid is explicit.

The original brief proposed Streamlit and pytest. TilKit instead uses Python
standard-library HTTP, JSON, CSV, SQLite, unittest, and a static HTML/CSS/JS
interface, avoiding runtime dependencies. Do not expose the local server on a
public port.
