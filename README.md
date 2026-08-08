# voxa-core

The reusable narration-to-structured-data engine extracted from
[Voxa](https://github.com/cvegaz/voxa) per ADR-0018. It packages the
domain-agnostic core — audio transcription, LLM context enrichment and field
extraction, response parsing, and Excel export — so multiple products (Voxa
itself, `playpro_stats`, and future variants) can share one battle-tested engine
instead of forking it.

## What it contains

- **Services** (`voxa_core.services`)
  - `WhisperTranscriptionService` — speech-to-text via OpenAI Whisper (`whisper-1`),
    with language pinning and retry/backoff on transient errors.
  - `LLMEnrichmentService` — turns a user context + column schema into an enriched,
    per-language reference context (`gpt-4o-mini`).
  - `LLMExtractionService` — sends a prompt to the LLM and returns its raw response.
  - `ResponseParser` — parses the LLM's JSON against a `ColumnSchema`, filling
    missing/null fields and normalizing date-typed columns.
  - `ExcelExporter` — rebuilds a clean `.xlsx` in memory from schema + records.
  - `SchemaExtractor` — reads a template's first three rows into a `ColumnSchema`.
- **Models** (`voxa_core.models`) — the generic data contracts: `CamelModel`,
  `ColumnDef`, `ColumnSchema`, `ValidationResult`, `RecordValue`, `ExtractionResult`.
- **`date_normalizer`** — per-language date normalization (ES → `17-sep-2026`,
  EN → `09/17/2026`).
- **`exceptions`** — the domain exceptions (`LLMUnavailableError`,
  `LLMInvalidResponseError`, `WhisperUnavailableError`, `WhisperEmptyResponseError`,
  `WhisperNoSpeechError`).
- **`interfaces.PromptBuilder`** — the one extension seam. Each product supplies its
  own domain extraction prompt (Voxa: a generic flat-row prompt; `playpro_stats`: a
  football game-state + roster prompt).

## Install

```bash
pip install -e ".[test]"
```

## Run tests

```bash
pytest
```

## Design notes

voxa-core is **framework-agnostic by design** — it has no FastAPI, web, or database
dependency. The OpenAI-backed services accept an optional `AsyncOpenAI` client in
their constructor (falling back to `OPENAI_API_KEY`), which keeps them easy to inject
and mock. Products wire these services into their own transport, persistence, and
prompt layers.

## License

voxa-core is **source-available**, not open source. It is licensed under the
[PolyForm Noncommercial License 1.0.0](LICENSE.md): you may read, study, run, and
build on it for any **noncommercial** purpose (personal, research, education,
evaluation), but **commercial use is not granted** under this license.

The engine powers the licensor's own commercial products (e.g. PlayPro Stats);
the licensor retains all rights to use it commercially. **For a commercial
license, contact Carlos Vega — <https://playprosystems.com>.**
