# PDF Context Tree

Python pipeline that turns PDFs into searchable hierarchical text structures
for LLM retrieval and context construction.

It uses layout signals such as font size, weight, indentation, and grouping to
infer document structure, compresses repeated nodes, and supports fuzzy search
that returns nearby ancestors, siblings, and children instead of isolated text
chunks.

## Pipeline

1. `create.py` extracts text with `pdfminer.six` and builds a document tree.
2. `clean.py` compresses repeated or redundant nodes.
3. `search.py` performs fuzzy search and returns contextual matches.

## Repository Layout

```text
elastic_struct/
├── create.py
├── clean.py
├── search.py
├── tree_io.py
├── pdfs/
├── output/
└── compressed_output/
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cd elastic_struct
python3 create.py
python3 clean.py
python3 search.py
```

When prompted, enter a normal search and a fuzzy search, for example:

```text
compiler python
normal
```

## Example Output

```text
page (Level 0): Page 1
  header (Level 2): EXPERIENCE
    paragraph (Level 3): Software Engineering Intern
      paragraph (Level 6): 06/2024 - 08/2024
```

Searching for a leaf can then return the match together with its enclosing
section and nearby structure.

## Current Limitations

- The scripts use prompts rather than command-line flags.
- Parsing uses layout heuristics rather than a learned document parser.
- The package directory still uses the historical `elastic_struct` name.
- Unit tests and benchmark documents have not yet been added.
