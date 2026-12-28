# On-device document Q&A

Answers questions about India's National Education Policy 2020 and cites the page and passage.
Everything runs locally: no paid API, no cloud model.

## Setup
1. Install Ollama from https://ollama.com
2. `ollama pull llama3.2:3b` and `ollama pull nomic-embed-text`
3. `pip install -r requirements.txt`
4. Download the document to `data/nep2020.pdf` from
   https://law.odisha.gov.in/sites/default/files/2020-08/nationalpolicy2020.pdf

## Run
    python rag.py ingest data/nep2020.pdf
    python rag.py chat

## How it works
PDF text is split page by page into 180-word passages (40-word overlap), embedded locally,
and the 5 most similar passages are given to the model. IDs such as `p12-c1` mean PDF page 12,
passage 1. The PDF page number can differ from the number printed on the page.

## Limitations
- Passages do not cross page boundaries.
- A valid citation shows which passage was cited, not that it supports the claim.
- Refusal of unanswerable questions depends on the model following the prompt.

## Evaluation
    python eval.py run vector     # before
    python eval.py run hybrid     # after: the one change (retrieval method)
    python eval.py report         # writes RESULTS.md

Check the `correct` and `made_up` columns (1 or 0) in `results_*.csv` by hand, then rerun `report`.
Gold pages refer to the 71-page copy linked above.
