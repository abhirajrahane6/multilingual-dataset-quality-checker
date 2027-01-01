# Multilingual Dataset Quality Checker

A small, dependency-free Python command-line tool that validates **JSONL
datasets for Hindi / Marathi / English AI data** before they are used for
training, fine-tuning or evaluation.

Bad records — broken JSON, missing responses, duplicated prompts, a Hindi
record accidentally written in English, and so on — are easy to miss in a
large file and expensive to discover after training. This tool scans a
dataset line by line, reports every problem with its line number, and
summarises the dataset (language mix, text lengths, dominant script) so the
data can be fixed before it is used.

- **Python 3.9+**, standard library only — nothing to `pip install`.
- Works on any JSONL file; the expected fields are configurable.
- Console summary plus optional **JSON** and **Markdown** reports.
- Meaningful exit codes, so it can gate a data pipeline or CI job.

## Features / checks

| Check | Severity | What it catches |
| --- | --- | --- |
| `invalid_json` | error | A line that is not valid JSON |
| `not_an_object` | error | A JSON line that is not an object (e.g. a list) |
| `missing_field` | error | A required field is absent |
| `empty_field` | error | A required field is `null`, `""` or whitespace only |
| `invalid_field_type` | error | A text field that is not a string (e.g. a number) |
| `duplicate_id` | error | The same record id used more than once |
| `duplicate_prompt` / `duplicate_response` | warning | Same text repeated after normalization (case, extra spaces and edge punctuation are ignored) |
| `text_too_short` / `text_too_long` | warning | Text outside the configured character limits |
| `script_mismatch` | warning | Declared language does not match the dominant script — e.g. `hi`/`mr` text in Latin letters, or `en` text in Devanagari |
| `unknown_language` | warning | Language value is not `hi`, `mr`, `en` or a known alias |

It also reports, for the whole dataset:

- total / blank / valid / invalid line counts,
- errors and warnings, overall and per issue type,
- **language distribution** (`en`, `hi`, `mr`, plus any unknown values),
- **dominant-script distribution** per text field (Devanagari vs Latin),
- **length statistics** per text field: character and word count
  min / max / average.

### About the script/language heuristic

Hindi and Marathi are normally written in the **Devanagari** script and
English in the **Latin** script. The checker counts Devanagari and Latin
characters (using `unicodedata` ranges; digits and punctuation are ignored)
and warns when less than half of the counted characters belong to the
expected script. It needs at least 3 script characters before judging, so
short fragments, numbers and code-like text are left alone.

This is a heuristic, not language identification: transliterated Hindi or
Marathi written in Latin letters (Hinglish / Roman Marathi) will be flagged
for human review. That is why it is a *warning*, not an error. Accepted
language values are `hi`, `mr`, `en`, the three-letter codes (`hin`,
`mar`, `eng`), full names (`hindi`, `marathi`, `english`) and regional
forms such as `hi-IN` or `en_US`.

## Installation

None needed. Clone or download this folder and run it with Python 3.9 or
newer:

```bash
cd multilingual-dataset-quality-checker
python3 --version   # 3.9 or newer
```

Optionally, `pip install .` installs a `multilingual-dataset-checker`
console command (the package itself has no dependencies).

## Usage

Check the bundled sample dataset (it intentionally contains flawed records,
see below):

```bash
python3 -m multilingual_dataset_checker examples/sample_dataset.jsonl
```

Equivalent convenience entry point:

```bash
python3 check_dataset.py examples/sample_dataset.jsonl
```

Also write JSON and Markdown reports:

```bash
python3 -m multilingual_dataset_checker examples/sample_dataset.jsonl \
    --json-output report.json \
    --markdown-output report.md
```

Check the bundled clean dataset (exits with code 0):

```bash
python3 -m multilingual_dataset_checker examples/clean_dataset.jsonl
```

Custom fields and length limits — for example a dataset that uses
`instruction`/`output` instead of `prompt`/`response`:

```bash
python3 -m multilingual_dataset_checker my_dataset.jsonl \
    --required-fields id,instruction,output,language \
    --text-fields instruction,output \
    --min-chars 5 \
    --max-chars 4000
```

Fail on warnings too (useful in CI):

```bash
python3 -m multilingual_dataset_checker my_dataset.jsonl --strict
```

### All options

```text
usage: multilingual-dataset-checker [-h] [--required-fields REQUIRED_FIELDS]
                                    [--text-fields TEXT_FIELDS]
                                    [--id-field ID_FIELD]
                                    [--language-field LANGUAGE_FIELD]
                                    [--min-chars MIN_CHARS]
                                    [--max-chars MAX_CHARS]
                                    [--json-output PATH]
                                    [--markdown-output PATH] [--strict]
                                    [--max-issues-shown MAX_ISSUES_SHOWN]
                                    input

positional arguments:
  input                 Path to the .jsonl dataset to check

options:
  --required-fields     Comma-separated required fields
                        (default: id,prompt,response,language)
  --text-fields         Comma-separated text fields to length/duplicate/script
                        check (default: prompt,response)
  --id-field            Field used as record id (default: id)
  --language-field      Field holding the declared language (default: language)
  --min-chars           Warn when a text field is shorter than this (default: 10)
  --max-chars           Warn when a text field is longer than this (default: 2000)
  --json-output PATH    Also write the full report as JSON
  --markdown-output PATH
                        Also write the full report as Markdown
  --strict              Exit with code 1 on warnings as well as errors
  --max-issues-shown    Maximum issues printed to the console (default: 50)
```

### Exit codes

| Code | Meaning |
| ---: | --- |
| 0 | No errors found (warnings allowed, unless `--strict`) |
| 1 | Errors found — or warnings found with `--strict` |
| 2 | Usage error, or the input/output file could not be read/written |

## Input format

One JSON object per line (JSON Lines / `.jsonl`), UTF-8 encoded. With the
default options each record is expected to look like:

```json
{"id": "en-001", "prompt": "What is the capital of India?", "response": "The capital of India is New Delhi.", "language": "en"}
{"id": "hi-001", "prompt": "भारत की राजधानी क्या है?", "response": "भारत की राजधानी नई दिल्ली है।", "language": "hi"}
{"id": "mr-001", "prompt": "महाराष्ट्राची राजधानी कोणती आहे?", "response": "महाराष्ट्राची राजधानी मुंबई आहे.", "language": "mr"}
```

Extra fields are ignored, blank lines are skipped (and counted), and a
UTF-8 byte-order mark at the start of the file is tolerated.

### Sample datasets

- `examples/sample_dataset.jsonl` — 13 lines: 3 good records (English,
  Hindi, Marathi) followed by intentionally flawed ones. Each record carries
  a `_note` field explaining whether it is good or which flaw it demonstrates
  (duplicate id, duplicate prompt, missing response, empty prompt, invalid
  JSON, script mismatches in both directions, very short prompt, very long
  response, unknown language). Running the checker on it exits with code 1.
- `examples/clean_dataset.jsonl` — the 3 good records only; exits with
  code 0 and reports no issues.

## Example output

Running on the sample dataset:

```text
$ python3 -m multilingual_dataset_checker examples/sample_dataset.jsonl
Dataset quality report: examples/sample_dataset.jsonl
------------------------------------------------------------
Total lines:          13
Blank lines:          0
Valid JSON records:   12
Invalid JSON lines:   1
Errors:               4 (on 4 line(s))
Warnings:             8 (on 6 line(s))
Language distribution: en=6, hi=3, mr=2, xx=1
Dominant script (per text field): devanagari=8, latin=14
Length 'prompt': chars min=3 max=60 avg=29.45 | words min=1 max=9 avg=5.09 (n=11)
Length 'response': chars min=20 max=2774 avg=283.91 | words min=4 max=425 avg=44.18 (n=11)

Issues by type:
  duplicate_id           1
  duplicate_prompt       1
  empty_field            1
  invalid_json           1
  missing_field          1
  script_mismatch        4
  text_too_long          1
  text_too_short         1
  unknown_language      1

Issues:
  [ERROR] line 4 (id=en-001) duplicate_id: Duplicate id 'en-001' (first seen on line 1)
  [WARNING] line 5 (id=en-002) duplicate_prompt: Field 'prompt' duplicates the text on line 1 (after normalization)
  [ERROR] line 6 (id=hi-002) missing_field: Required field 'response' is missing
  [ERROR] line 7 (id=mr-002) empty_field: Required field 'prompt' is empty or whitespace only
  [ERROR] line 8 invalid_json: Line is not valid JSON: Expecting property name enclosed in double quotes (column 62)
  ...
  [WARNING] line 13 (id=xx-001) unknown_language: Language 'xx' is not one of hi/mr/en (or a known alias)
```

## Report format

### JSON (`--json-output`)

```json
{
  "source": "examples/sample_dataset.jsonl",
  "summary": {
    "total_lines": 13,
    "blank_lines": 0,
    "valid_json_records": 12,
    "invalid_json_lines": 1,
    "errors": 4,
    "warnings": 8,
    "lines_with_errors": 4,
    "lines_with_warnings": 6,
    "issue_counts_by_code": { "duplicate_id": 1, "invalid_json": 1 }
  },
  "language_distribution": { "en": 6, "hi": 3, "mr": 2, "xx": 1 },
  "script_distribution": { "devanagari": 8, "latin": 14 },
  "length_statistics": {
    "prompt": {
      "count": 11,
      "chars": { "min": 3, "max": 60, "avg": 29.45 },
      "words": { "min": 1, "max": 9, "avg": 5.09 }
    }
  },
  "config": {
    "required_fields": ["id", "prompt", "response", "language"],
    "text_fields": ["prompt", "response"],
    "id_field": "id",
    "language_field": "language",
    "min_text_chars": 10,
    "max_text_chars": 2000
  },
  "issues": [
    {
      "line": 4,
      "severity": "error",
      "code": "duplicate_id",
      "message": "Duplicate id 'en-001' (first seen on line 1)",
      "record_id": "en-001",
      "field": "id"
    }
  ]
}
```

(Values above are abridged; a real report lists every issue.)

### Markdown (`--markdown-output`)

A shareable report with a summary table, language-distribution and
length-statistics tables, issue counts by type, and a details table with
one row per issue (line, severity, code, record id, field, message).

## Project structure

```text
multilingual-dataset-quality-checker/
├── check_dataset.py                  # convenience entry point
├── multilingual_dataset_checker/
│   ├── __init__.py                   # public API exports
│   ├── __main__.py                   # python3 -m multilingual_dataset_checker
│   ├── checker.py                    # core validation logic + statistics
│   ├── script_detect.py              # Devanagari/Latin detection, language aliases
│   ├── report.py                     # console / JSON / Markdown rendering
│   └── cli.py                        # argument parsing, exit codes
├── examples/
│   ├── sample_dataset.jsonl          # good + intentionally flawed records
│   └── clean_dataset.jsonl           # only good records
├── tests/
│   ├── test_checker.py
│   ├── test_script_detect.py
│   └── test_cli_and_report.py
├── pyproject.toml
└── README.md
```

The checker logic (`checker.py`, `script_detect.py`) is independent of the
CLI, so it can also be imported:

```python
from multilingual_dataset_checker import check_file

report = check_file("my_dataset.jsonl")
print(report.error_count, report.warning_count)
print(report.language_distribution)
for issue in report.issues:
    print(issue.line_number, issue.severity, issue.code, issue.message)
```

## Running the tests

Standard-library `unittest`, no test dependencies:

```bash
python3 -m unittest discover -s tests -v
```

The tests cover script detection and language aliases, every core check
(invalid JSON, missing/empty fields, duplicate ids and normalized duplicate
text, short/long text, script mismatch in both directions, unknown
language), length statistics, JSON/Markdown/console rendering, configurable
fields, and the CLI exit codes (0 clean, 1 errors / strict warnings,
2 missing file).

## Limitations

- Script detection is a heuristic: it cannot tell Hindi from Marathi (both
  use Devanagari), and transliterated Hindi/Marathi in Latin letters is
  flagged as a mismatch warning for human review.
- Duplicate detection is exact after normalization; near-duplicates with
  reworded text are not detected.
- The whole file is streamed line by line, but normalized prompt/response
  texts are kept in memory for duplicate detection, so extremely large
  datasets will use memory proportional to their text size.

## Future improvements

- Near-duplicate detection (e.g. token shingles / Jaccard similarity).
- Optional allow-list for transliterated (Roman Hindi/Marathi) records.
- Per-language length statistics and prompt/response length-ratio checks.
- Checks for placeholder text (`TODO`, `Lorem ipsum`), repeated-character
  spam and excessive punctuation.
- A `--fix` mode that writes a cleaned copy (dropping invalid/duplicate
  records) without touching the original file.
- Support for CSV/TSV input and for chat-style `messages` records.

## License

MIT — see [LICENSE](LICENSE).
