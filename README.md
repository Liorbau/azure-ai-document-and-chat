# Azure GenAI: form extraction and a medical services chatbot

Two independent parts on Azure AI, sharing one Python project and one `.env`.

- **Part 1** reads a National Insurance form 283 (PDF or image, Hebrew or English) and returns its fields as JSON, with a status and the source of every field.
- **Part 2** is a stateless chatbot service that collects a member's details in conversation, then answers questions about their health fund's services from the provided HTML pages.

Built with the Azure OpenAI and Document Intelligence SDKs directly, with no orchestration framework.

## Setup

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cp .env.example .env
```

Fill `.env` with the Azure endpoints and keys. The example sets both deployment names to `gpt-4o`.

| Variable | Used by |
|---|---|
| `DOCUMENT_INTELLIGENCE_ENDPOINT`, `DOCUMENT_INTELLIGENCE_KEY` | Part 1 OCR |
| `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_KEY`, `AZURE_OPENAI_API_VERSION` | both parts |
| `EXTRACTION_MODEL_DEPLOYMENT` | Part 1 |
| `CHATBOT_MODEL_DEPLOYMENT` | Part 2 |
| `CHATBOT_API_URL` (optional, default `http://localhost:8000`) | Part 2 UI |

Run the tests and the linter:

```bash
uv run pytest
uv run ruff check .
```

## The two parts

| Part | What it does | Run it |
|---|---|---|
| [Part 1: form 283 field extraction](part1_form_extraction/README.md) | Form to JSON, with a status and source per field, plus an accuracy evaluation | `uv run python -m streamlit run part1_form_extraction/app.py` |
| [Part 2: medical services chatbot](part2_medical_chatbot/README.md) | Stateless FastAPI service and a Streamlit chat | see its README (two processes) |

Each part's README explains how it works, with a flowchart, its results and its known limitations. Design decisions and their reasons for both parts are in [docs/DECISIONS.md](docs/DECISIONS.md).

## Repository layout

```
common/                  shared: settings, Azure OpenAI clients, ID check digit, text normalization
part1_form_extraction/   Part 1 code and README
part2_medical_chatbot/   Part 2 code and README
tests/                   mirrors both parts
docs/DECISIONS.md        design decisions
phase1_data/, phase2_data/   the provided forms and HTML pages
```
