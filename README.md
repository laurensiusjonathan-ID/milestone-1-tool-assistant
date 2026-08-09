# Milestone 1 — Tool-Using Assistant

A small, interactive CLI assistant that can **call tools** to do real work instead of guessing. Built on the Anthropic Messages API (runs against any Anthropic-compatible endpoint — defaults to **GLM-4.7**), it demonstrates a clean tool-loop: the model reasons, calls a tool, reads the result, and continues until it has a final answer.

It ships with three tools that chain together naturally — read a document, do exact math, and convert currencies:

```
read_data(example1.txt)            → full text of a medical claim form
calculator("479924+800000+500000") → "1779924"        (exact, no float drift)
get_fx_rate(IDR, USD)              → "5.6e-05"        (live exchange rate)
```

<img width="800" height="450" alt="week4" src="https://github.com/user-attachments/assets/e447e9c9-9a46-4e59-8d20-7bb1e572c879" />


---

## Features

- **Reactive tool loop** — the assistant decides which tool to call and feeds the result back into the conversation.
- **Three built-in tools** — document reader, exact calculator, and live FX lookup.
- **Safe by design** — calculator uses a bounded AST + `fractions.Fraction` (never `eval`); the file reader is sandboxed to an approved document root with a size cap.
- **Smart history window** — keeps the newest complete conversation turns (including full tool exchanges) so context stays coherent without growing unbounded.
- **Token & cost tracking** — live `in`/`out` token counts and an estimated USD cost.
- **Transcript export** — save the full conversation to a timestamped JSON file.
- **Slash commands** — `/reset`, `/tokens`, `/save`, `/quit`.

---

## Tech stack

| | |
|---|---|
| Language | Python ≥ 3.12 |
| LLM SDK | `anthropic` (Messages API) |
| Validation | `pydantic` |
| HTTP | `httpx` (FX tool) |
| Config | `python-dotenv` (`.env`) |
| Packaging | `uv` (src layout) |

---

## Getting started

### 1. Prerequisites

- [Python](https://www.python.org/) ≥ 3.12
- [uv](https://docs.astral.sh/uv/) — fast Python package manager

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root (already gitignored):

```dotenv
API_KEY=your-anthropic-compatible-api-key
BASE_URL_ANTHROPIC=https://your-anthropic-compatible-endpoint
BASE_URL_OPENAI=https://optional-openai-endpoint   # optional, not used by the chat
```

> The chat runs through `BASE_URL_ANTHROPIC` with `API_KEY`. To switch models, edit `MODEL` in `src/milestone_1_tool_assistant/config.py`.

### 4. Run the assistant

```bash
uv run python src/milestone_1_tool_assistant/chat.py
```

You'll get a `you>` prompt. Type a question, hit Enter, and chat.

---

## Usage

Just talk to it. For the demo, put documents in `src/milestone_1_tool_assistant/doc/` and ask the assistant to read and compute on them.

### Example session

```
you> Read example1.txt and tell me the total amount covered by the company in IDR, then convert it to USD.
bot> The company-covered total is Rp 1,779,924, which is about USD 99.65 at the current rate.

you> /tokens
in=1843 out=212 ≈ $0.0088

you> /save
saved export/transcript-20250101-120000.json

you> /quit
```

### Slash commands

| Command | Action |
|---|---|
| `/reset` | Clear conversation history **and** reset token/cost counters |
| `/tokens` | Show input/output token counts and an estimated cost |
| `/save` | Export the conversation to `export/transcript-<timestamp>.json` |
| `/quit` (or `exit`) | Quit the assistant |

---

## Tools

All tools are validated with Pydantic and return strings (errors are prefixed with `ERROR:`), so the model always gets a readable result.

### `calculator(expression)`
Exact arithmetic. Parses the expression with a bounded **AST** walker (no `eval`), allows only numeric literals and `+ - * / **` (plus unary `+/-`), and evaluates with **`fractions.Fraction`** so results are exact. Guards: input length, AST depth, and a strict integer-exponent cap.

- `"479924+800000+500000"` → `"1779924"`
- `"10/4"` → `"5/2"`
- `"2**0.5"` → `"ERROR: exponent must be an integer"`

### `read_data(path)`
Reads a text file from the **approved document root** (`src/milestone_1_tool_assistant/doc/`). Paths must be **relative** to that root — absolute paths and anything that escapes it (e.g. `../secret`) are rejected. A max-file-size check runs before reading; files are read as UTF-8 (BOM-tolerant).

- `"example1.txt"` → file contents
- `"../config.py"` → `"ERROR: path escapes the document root..."`

### `get_fx_rate(base, quote)`
Live currency conversion via the [ExchangeRate-API](https://www.exchangerate-api.com/) open-access endpoint (free, no key required). Returns the rate for 1 `base` in `quote`.

- `base=IDR, quote=USD` → `"5.6e-05"`

---

## Project structure

```
milestone-1-tool-assistant/
├── pyproject.toml
├── .env                       # your secrets (gitignored)
├── export/                    # saved transcripts land here
└── src/milestone_1_tool_assistant/
    ├── chat.py                # REPL + tool loop + history/token/cost logic
    ├── config.py              # API key, base URLs, model
    ├── doc/                   # approved document root for read_data
    │   └── example1.txt
    └── tools/
        ├── __init__.py        # TOOLS schema + REGISTRY
        ├── calculator.py      # safe AST + Fraction calculator
        ├── files.py           # sandboxed file reader
        └── fx.py              # live exchange-rate lookup
```

---

## Configuration knobs

Defined at the top of `chat.py` / `config.py` — tweak to taste:

| Setting | Default | Meaning |
|---|---|---|
| `MODEL` | `"glm-4.7"` | Model name sent to the API |
| `MAX_TURNS` | `2` | Number of complete conversation turns retained |
| `MAX_TOOL_CALLS` | `8` | Max tool calls in a single turn before stopping |
| `PRICE_IN` / `PRICE_OUT` | `3.0` / `15.0` | USD per 1M tokens for cost estimates (verify current pricing!) |
| `MAX_FILE_BYTES` | `200_000` | Size cap for `read_data` |
| `EXPORT_DIR` | `export/` | Where transcripts are saved |

---

## Notes

- **Token pricing** (`PRICE_IN`/`PRICE_OUT`) is a placeholder — update it to match your real provider rates before trusting `/tokens` costs.
- The console-script entry point (`milestone-1-tool-assistant`) currently prints a placeholder; run the chat via the `uv run python … chat.py` command above.

## Author

**laurensiusjonathan-ID** — laurensius92@gmail.com
