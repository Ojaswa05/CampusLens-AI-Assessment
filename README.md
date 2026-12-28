# Local RAG & AI-Readiness Ranking Assignment

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/Ollama-local%20models-000000)](https://ollama.com/)
[![License](https://img.shields.io/badge/License-not%20specified-lightgrey)](#)

A reproducible, mostly local assignment project that combines:

1. **Part A — Document-grounded question answering:** a small RAG system for India's National Education Policy 2020.
2. **Part C — University ranking:** a weighted ranking of 25 private universities for AI-enabled campus readiness.

The project uses no paid model API. Document ingestion and answering run through local Ollama models.

---

## Table of Contents

- [Results at a Glance](#results-at-a-glance)
- [Project Structure](#project-structure)
- [Part A: On-Device RAG](#part-a-on-device-rag)
- [Part C: AI-Readiness Ranking](#part-c-ai-readiness-ranking)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Evaluation](#evaluation)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)

---

## Results at a Glance

| Area | Outcome |
|---|---|
| RAG benchmark | **25/25 correct** for both vector and hybrid retrieval |
| Refusals | **5/5 unanswerable questions** refused correctly |
| Fabricated answers | **0** in the recorded run |
| Hybrid retrieval improvement | Average response time decreased from **49.00 s to 40.22 s** |
| Ranking leader | **SRM Institute of Science and Technology — 96.6/100** |
| Local resource target | Approximately **3 GB RAM** observed during evaluation |

> The benchmark was run against 25 questions: 10 easy, 10 hard, and 5 unanswerable.

## Project Structure

```text
assignment_parts_a_b_c/
├── README.md
├── top25.csv                  # Copy of the ranked output
├── part_a/
│   ├── rag.py                 # PDF ingestion, retrieval, and local chat
│   ├── eval.py                # Vector/hybrid benchmark runner
│   ├── questions.json         # 25 test questions and expected patterns
│   ├── requirements.txt       # Python dependencies
│   ├── RESULTS.md             # Generated evaluation summary
│   ├── results_vector.csv     # Vector-only run
│   ├── results_hybrid.csv     # Hybrid retrieval run
│   ├── data/
│   │   └── nep2020.pdf        # Source policy document
│   └── index/
│       ├── chunks.json        # Indexed passage metadata
│       └── vectors.npy        # Locally generated embeddings
└── part_c/
    ├── score.py               # University ranking implementation
    ├── top25.csv              # Ranked 25 universities
    └── README.md              # Part-specific ranking details
```

---

## Part A: On-Device RAG

### What It Does

The RAG pipeline:

1. Extracts text from the NEP 2020 PDF.
2. Splits each PDF page into overlapping text passages.
3. Generates local embeddings with `nomic-embed-text`.
4. Retrieves relevant passages using one of:
   - **Vector retrieval:** cosine similarity over embeddings.
   - **Hybrid retrieval:** reciprocal-rank fusion of embeddings and BM25.
5. Sends the retrieved passages and question to `llama3.2:3b`.
6. Restricts the model to the supplied passages and adds page/passage citations.

```mermaid
flowchart LR
    PDF[NEP 2020 PDF] --> Split[Page-aware text chunks]
    Split --> Embed[nomic-embed-text]
    Embed --> Index[(Local vector index)]
    User[User question] --> Retrieval{Vector or hybrid retrieval}
    Index --> Retrieval
    Retrieval --> Context[Top 5 passages]
    Context --> LLM[llama3.2:3b]
    User --> LLM
    LLM --> Answer[Answer + source citations]
```

### Indexing Strategy

| Setting | Value |
|---|---:|
| Passage size | 180 words |
| Overlap | 40 words |
| Retrieved passages | 5 |
| Boundary handling | Passages do not cross PDF pages |
| Citation format | `[p12-c1]` |
| LLM temperature | `0` |
| Context window | `4096` |

A citation such as `[p12-c1]` identifies PDF page 12 and passage 1 on that page. PDF page numbers may differ from the printed policy page numbers.

### Supported Commands

All commands in this section should be run from `part_a`.

```powershell
cd part_a

# Build or rebuild the local index
python rag.py ingest data\nep2020.pdf

# Ask one question
python rag.py ask "What is the target GER in higher education?"

# Start an interactive chat
python rag.py chat
```

Expected example output:

```text
The Gross Enrolment Ratio in higher education is targeted to reach 50% by 2035.

Source [p11-c4], page 11:
  "..."
```

The system will use this exact response when it cannot find an answer:

```text
I could not find this in the document.
```

The CLI also filters unrecognized citation IDs from its source list. A valid citation means that the model named a retrieved passage; it does not, by itself, prove that the claim is supported. Answers should still be checked against the source text.

---

## Part C: AI-Readiness Ranking

### Ranking Formula

The default weights prioritize academic quality while accounting for technical depth and public AI infrastructure.

| Component | Maximum points | Normalization |
|---|---:|---|
| Academic strength | 50 | University NIRF score / maximum university score × 50 |
| Engineering depth | 30 | Engineering NIRF score / maximum engineering score × 30 |
| Public AI infrastructure | 20 | 1.0 dedicated GPU, 0.5 announced lab/campus, 0.0 none found |

```text
Total = 50 × (Academic / Maximum Academic)
      + 30 × (Engineering / Maximum Engineering)
      + 20 × AI evidence
```

The ranking pool is limited to private universities and private deemed-to-be universities appearing in the NIRF 2025 University top 100.

### Generate the Ranking

Run this from `part_c`:

```powershell
cd part_c
python score.py
```

This prints the top five rankings and sensitivity alternatives, then writes `top25.csv`.

### Top Five

| Rank | University | Academic /50 | Engineering /30 | AI /20 | Total |
|---:|---|---:|---:|---:|---:|
| 1 | SRM Institute of Science and Technology | 47.1 | 29.5 | 20.0 | **96.6** |
| 2 | Thapar Institute | 42.5 | 27.3 | 20.0 | **89.8** |
| 3 | Amity University, Noida | 43.1 | 26.2 | 20.0 | **89.3** |
| 4 | BITS Pilani | 48.5 | 30.0 | 10.0 | **88.5** |
| 5 | Chandigarh University | 44.2 | 27.1 | 10.0 | **81.3** |

The full ranked 25 appears in [top25.csv](top25.csv) and [part_c/top25.csv](part_c/top25.csv).

### Sensitivity Analysis

The script also tests:

| Weighting | Meaning |
|---|---|
| `60 / 30 / 10` | Academic-heavy |
| `40 / 30 / 30` | Increased AI emphasis |
| `70 / 30 / 0` | No AI evidence |

Under the no-AI weighting, the top five are BITS Pilani, Amrita, SRM, VIT, and Manipal. SRM remains in the top five under every weighting tested.

---

## Prerequisites

- Windows 10/11, Linux, or macOS
- Python 3.10 or newer
- [Ollama](https://ollama.com/)
- A machine capable of running:
  - `llama3.2:3b`
  - `nomic-embed-text`

The recorded environment used roughly 3 GB memory for evaluation.

## Quick Start

### 1. Install Ollama

Install Ollama and confirm it is running:

```powershell
ollama --version
```

### 2. Pull the models

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

### 3. Create a Python environment

```powershell
cd part_a
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For Linux or macOS:

```bash
cd part_a
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Build and use the RAG index

```powershell
python rag.py ingest data\nep2020.pdf
python rag.py chat
```

---

## Evaluation

The evaluation compares embedding-only and hybrid retrieval against the same 25 questions.

Run from `part_a`:

```powershell
python eval.py run vector
python eval.py run hybrid
python eval.py report
```

The report rewrites [RESULTS.md](part_a/RESULTS.md) using both CSV result files.

### Recorded Metrics

| Metric | Vector | Hybrid |
|---|---:|---:|
| Accuracy (all 25) | 25/25 | 25/25 |
| Easy | 10/10 | 10/10 |
| Hard | 10/10 | 10/10 |
| Unanswerable refused | 5/5 | 5/5 |
| Made-up answers | 0 | 0 |
| Average response time | 49.00 s | 40.22 s |
| Peak memory | 3.02 GB | 3.02 GB |

### Evaluation Notes

- `warm up` is executed before each timed run to reduce model-loading variance.
- `correct` and `made_up` are initially produced by regex and refusal checks.
- `gold_page_retrieved` checks whether the answer run retrieved the expected page.
- Automated metrics should be manually reviewed before publication.
- The PDF index must exist before an evaluation run.

---

## Limitations

### RAG

- A scanned PDF needs OCR because the pipeline depends on extractable text.
- Indexing is per PDF page and does not merge passages across page boundaries.
- Retrieval quality depends on chunking, embedding, and the top-K setting.
- The model can still misinterpret retrieved text or follow an imperfect citation format.
- A valid citation only demonstrates that a passage ID was named, not that its claim is factual.
- Refusal quality depends on the model following the system prompt.
- University ranking evidence is separate from the NEP RAG system.

### University Ranking

- AI evidence is based on a limited public-infrastructure search.
- `0` means “not found,” not “confirmed absent.”
- Engineering data may be incomplete or use a missing/unlisted score as zero.
- The pool is limited to universities in the NIRF university top 100.
- Weight choices are subjective and should not be interpreted as an official ranking.
- Sources and the data collection date should be rechecked before reuse.

---

## Troubleshooting

| Problem | Check |
|---|---|
| `ollama` connection error | Start Ollama and run `ollama list` |
| Missing embedding model | Run `ollama pull nomic-embed-text` |
| Missing LLM | Run `ollama pull llama3.2:3b` |
| `No index yet` | Run `python rag.py ingest data\nep2020.pdf` from `part_a` |
| No text extracted | Replace the scanned PDF or run OCR first |
| Missing evaluation CSV | Run both `python eval.py run vector` and `python eval.py run hybrid` |
| Wrong working directory | Run scripts from `part_a` or `part_c`, as shown above |
| Slow responses | Warm up Ollama, close other applications, or allow more local memory |

## Source Data

- NEP 2020 source PDF: the project includes `part_a\data\nep2020.pdf`.
- University ranking data and public AI evidence sources are documented in [part_c/README.md](part_c/README.md).
