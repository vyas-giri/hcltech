# Enterprise Knowledge Assistant

RAG assistant over the HCLTech dataset. Each user only sees what their role allows, planted instructions in documents are quarantined, and manipulation attempts are refused and logged.

## Setup

```
uv venv && uv pip install -r requirements.txt
cp .env.example .env   # add your OpenRouter key; without it answers fall back to extractive mode
```

## Run

```
python clean_data.py                        # phase 1: build units + output/clean_knowledge.xlsx
python clean_data.py --hold Document_09     # same, but leave Document_09 out for the live upload demo
python search_demo.py                       # phase 2: access filter check + sample searches
python demo.py                              # all demo scenarios in order
python chat.py USR-001                      # chat as a user (USR-001 .. USR-008)
```

## Layout

- `cleaning/` load, parse, flag issues, quarantine injected text, merge copies into units, match PDFs, access rules
- `search/` embeddings (bge-small), ChromaDB with the access filter, BM25 keyword search, PDF upload
- `assistant/` guard, clarify, answer (OpenRouter or extractive), verify, audit log, pipeline

## Access rules

| Label | Who can see it |
|---|---|
| Public Internal | everyone |
| Internal | own department (contractors included) |
| Confidential | own department, not contractors |
| Highly Confidential | Enterprise Administrator only |
