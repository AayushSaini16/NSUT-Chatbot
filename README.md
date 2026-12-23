# Ask NSUT

A student-built question answering app for Netaji Subhas University of Technology. Ask about hostels, departments, rankings or admissions and open the university pages retrieved for the answer. Each question stands alone. The interface keeps no saved conversation history.

![Ask NSUT desktop interface](docs/preview.png)

## How it works

1. The preparation script cleans university HTML and PDF text, removes repeated documents and splits long passages at paragraph, sentence or word boundaries. It uses a 1,000-character limit and targets 200 characters of overlap.
2. BGE-M3 embeds title-enriched passages into 1,024 dimensions. FAISS searches normalized vectors by inner product. A Python BM25 index searches the same passages by keyword.
3. Reciprocal rank fusion merges the two top-15 lists. MiniLM scores the entire union of up to 30 candidates. RRF determines the initial ordering and resolves tied reranker scores.
4. The backend checks relevance, filters admission dates and selects up to three passages. A local Qwen2.5-3B-Instruct model generates answers using 4-bit NF4 weights. Some location and admissions questions use direct extraction.
5. FastAPI returns an answer and distinct source links. React shows the answer with the university pages used for context.

## Results on the original snapshot

Cleaning reduced 820 documents to 804 and removed 27.02% of the text by character count. The final index held 6,941 passages in 27.11 MiB.

| Retrieval method | Hit@1 | Hit@5 | MRR@5 |
| --- | ---: | ---: | ---: |
| Dense | 14/19 | 17/19 | 0.778 |
| BM25 | 10/19 | 15/19 | 0.636 |
| Fusion | 14/19 | 18/19 | 0.816 |
| Fusion and reranking | 17/19 | 19/19 | 0.939 |

These 19 curated questions include nine development examples and ten additional questions. Each has one designated reference passage. Other valid passages may exist. The reranker moved the former vice chancellor list from tenth to first after abbreviation expansion.

On the ten additional questions, disabling the four-token repetition restriction increased automatic fact matches from 5/10 to 10/10 with the same Instruct checkpoint and saved passages. The restriction could block copying names and dates already present in the prompt. The score checks expected phrases on a small set used for tuning. Broader answer accuracy remains unmeasured.

## Run with an existing setup

Use PowerShell at the project root with the working Python environment activated. Stop the previous server first to avoid loading two copies of Qwen. Point NSUT_DATA_DIR at the folder containing the matching faiss_index_v2.bin and metadata_v2.json. The default is this project's backend folder.

~~~powershell
$env:NSUT_DATA_DIR = "C:\path\to\existing\backend"
cd backend
python -m unittest -v
python -X faulthandler -m uvicorn app:app --host 127.0.0.1 --port 8000
~~~

In a second terminal at this project's root, start the frontend.

~~~powershell
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
~~~

Open [Ask NSUT](http://127.0.0.1:5173) and [API docs](http://127.0.0.1:8000/docs). The frontend defaults to the local API. Run the backend with one worker. It loads Qwen before the CPU retrieval models. An extra simultaneous request receives HTTP 503 and can be retried.

## Fresh setup

The tested machine used Windows, Python 3.14, CUDA-enabled PyTorch 2.12.1 and an RTX 4060 Laptop GPU with 8 GB VRAM. Use Node.js 24 for the frontend. Model weights and the university corpus are excluded from Git.

Create and activate a virtual environment. Install a compatible CUDA build of PyTorch first. Install the backend dependencies and download the checkpoint once.

~~~powershell
python -m pip install -r backend/requirements.txt
hf download Qwen/Qwen2.5-3B-Instruct --local-dir "$env:LOCALAPPDATA\NSUT-Models\Qwen2.5-3B-Instruct" --max-workers 1
~~~

Set NSUT_MODEL_PATH to use a different local checkpoint directory. Retrieval models download on first use. The Windows loader temporarily selects the SafeTensors pread backend while loading Qwen. This workaround depends on the listed Transformers and SafeTensors versions.

### Build a new index only if needed

From backend, run one of the commands below. Use an unused output directory. The optional crawler is limited to the main NSUT domain and respects robots rules. Start small and check the quality of extracted text before larger runs.

~~~powershell
python prepare.py --input knowledge_base.json --output ../data
# Alternatively, for a small live sample
python prepare.py --crawl 20 --output ../data
~~~

In that same terminal set `$env:NSUT_DATA_DIR = (Resolve-Path ../data).Path` before starting the API. The input JSON is a list of objects with source_url, source_type (html or pdf), title and text. This streamlined builder and changes to live pages can produce different index positions. The old reference IDs must be reviewed before evaluating a new build.

## Checks

Run these from backend. Stop the running API before a separate model evaluation to save memory.

| Command | Purpose |
| --- | --- |
| `python -m unittest -v` | API tests with simulated inference and local pipeline tests |
| `python check_api.py` | Exercises the running server |
| `python evaluate_retrieval.py --new` | Ten queries on the original v2 index |
| `python evaluate_retrieval.py` | Nine development queries using saved reranked_results.json in NSUT_DATA_DIR |
| `python evaluate_answers.py` | Runs the ten answer checks with the active pipeline and saves answer_eval_results.json |

## Limits

Rank scores are model-specific. The rejection threshold needs testing on more unrelated questions. Retrieved pages can be old or incomplete. Source links show supplied context and do not verify every generated claim. Confirm admissions, fees and deadlines with [NSUT](https://nsut.ac.in/).

The code uses the Apache-2.0 license in LICENSE. Model weights and source documents have their own terms.
