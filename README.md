# PDF Context Tree

`elastic-struct` is a Python project for turning PDFs into searchable hierarchical text structures that are more useful for LLM retrieval and context construction. It extracts layout-aware text using font size, weight, indentation, and grouping heuristics, writes the result as a tree, compresses repeated nodes, and supports fuzzy search over the generated structure.

Recommended repo name: `pdf-context-tree`

## Why This Project Is Interesting

- Goes beyond plain OCR/text extraction by preserving document structure.
- Uses PDF layout signals like indentation, font size, and font weight to infer hierarchy.
- Includes a post-processing step to compress redundant tree nodes.
- Supports fuzzy tree search with local context, which is useful for resumes, papers, and semi-structured documents.
- Makes PDF content more LLM-friendly by preserving section boundaries and reducing noisy flat text dumps.
- Helps build better retrieval context because matches can be returned with nearby ancestors, siblings, and children instead of isolated chunks.

## Why It Helps LLMs

Most PDF extraction pipelines flatten documents into raw text, which loses the structure that models need to reason well about sections, headers, bullet groups, and nearby context. This project was built to improve that step.

Instead of feeding an LLM a long unstructured dump, this pipeline creates a hierarchy-aware intermediate representation that can be:

- compressed to remove redundant structure,
- searched with fuzzy matching,
- expanded with surrounding tree context,
- and passed to an LLM as cleaner, more relevant context.

That makes it a better fit for:

- retrieval-augmented generation over resumes, papers, or reports,
- document question answering,
- semantic search over semi-structured PDFs,
- and preprocessing pipelines for downstream LLM agents.

## How It Works

1. `create.py` extracts text blocks from PDFs with `pdfminer.six`.
2. It classifies blocks as headers, paragraphs, or list items.
3. It assigns hierarchy levels using layout characteristics.
4. `clean.py` compresses repeated nodes in the tree output.
5. `search.py` performs fuzzy search against the structured output and returns contextual matches.
6. Those contextual matches can be used as higher-quality input for LLM prompts or retrieval pipelines.

## Repo Structure

```text
.
├── README.md
├── requirements.txt
├── .gitignore
└── elastic_struct/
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
pip install -r requirements.txt
cd elastic_struct
python3 create.py
python3 clean.py
python3 search.py
```

When prompted in `search.py`, enter a query like:

```text
compiler python
normal
```

## Example Output

Raw extracted structure:

```text
page (Level 0): Page 1
  header (Level 2): EXPERIENCE
    paragraph (Level 3): Geico Software Engineering Intern
      paragraph (Level 6): Palo Alto, CA 06/2024 - 08/2024
```

That structure can then be searched with fuzzy matching to retrieve the match plus nearby ancestors, siblings, and children. In practice, that means an LLM can receive a focused subtree like "section -> subsection -> bullet" instead of a noisy full-document text blob.

## Current Strengths

- Practical end-to-end pipeline from raw PDF to searchable structure.
- Clear decomposition into extraction, compression, and search.
- Strong story for LLM preprocessing and retrieval quality improvement.
- Good project for discussing document intelligence, parsing heuristics, and information retrieval in interviews.

## Good Next Steps

- Add a CLI with flags for input/output directories and thresholds.
- Add unit tests for parsing, hierarchy assignment, and tree compression.
- Add a few benchmark documents and before/after screenshots in the README.
- Export JSON in addition to text for downstream apps.
- Add a small demo notebook or Streamlit app for interactive search.
- Add an example RAG pipeline that retrieves a subtree and feeds it to an LLM for question answering.

## Notes

- The current project code lives in the `elastic_struct/` subdirectory.
- Sample PDFs and generated outputs are included for demonstration.
