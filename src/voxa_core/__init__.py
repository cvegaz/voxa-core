"""voxa-core — reusable narration-to-structured-data engine.

Framework-agnostic building blocks extracted from Voxa (ADR-0018): audio
transcription (Whisper), LLM context enrichment and field extraction, JSON
response parsing with date normalization, and in-memory Excel export. Products
compose these services and supply their own domain prompt via the
``PromptBuilder`` seam.
"""

from voxa_core.exceptions import (
    LLMInvalidResponseError,
    LLMUnavailableError,
    WhisperEmptyResponseError,
    WhisperNoSpeechError,
    WhisperUnavailableError,
)
from voxa_core.interfaces import PromptBuilder
from voxa_core.models import (
    CamelModel,
    ColumnDef,
    ColumnSchema,
    ExtractionResult,
    RecordValue,
    ValidationResult,
)
from voxa_core.services.excel_exporter import ExcelExporter
from voxa_core.services.llm_enrichment_service import LLMEnrichmentService
from voxa_core.services.llm_extraction_service import LLMExtractionService
from voxa_core.services.response_parser import ResponseParser
from voxa_core.services.schema_extractor import SchemaExtractor
from voxa_core.services.whisper_service import WhisperTranscriptionService

__version__ = "0.1.0"

__all__ = [
    # models
    "CamelModel",
    "ColumnDef",
    "ColumnSchema",
    "ValidationResult",
    "RecordValue",
    "ExtractionResult",
    # exceptions
    "LLMUnavailableError",
    "LLMInvalidResponseError",
    "WhisperUnavailableError",
    "WhisperEmptyResponseError",
    "WhisperNoSpeechError",
    # services
    "WhisperTranscriptionService",
    "LLMExtractionService",
    "LLMEnrichmentService",
    "ResponseParser",
    "ExcelExporter",
    "SchemaExtractor",
    # interfaces
    "PromptBuilder",
]
