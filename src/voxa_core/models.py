"""Generic data contracts shared across the voxa-core engine.

These are the domain-agnostic Pydantic models: the camelCase-bridging base, the
column schema describing a data-capture template, a validation result, and the
extracted-record value contracts. Product-specific models (sessions, request/
response envelopes, persistence rows) stay in each product's own codebase.
"""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """API-facing base model: snake_case in Python, camelCase in JSON."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class ColumnDef(CamelModel):
    """A single column in a data-capture schema (name, data type, example).

    The 1-based ``index`` is only lower-bounded: a column-count cap (e.g. Voxa's
    free-tier limit of 8) is a *product* policy enforced by that product's own
    validator, not an invariant of the engine — playpro_stats, for instance, uses
    a ~45-field play schema.
    """

    index: int = Field(ge=1)
    name: str
    data_type: str
    example_value: str


class ColumnSchema(CamelModel):
    """A full data-capture schema: an ordered, non-empty list of columns.

    No upper bound on column count — see ``ColumnDef`` on why the cap belongs to
    the product, not the engine.
    """

    columns: list[ColumnDef] = Field(min_length=1)


class ValidationResult(BaseModel):
    """Result of a file or context validation operation. Internal model."""

    is_valid: bool
    error_code: Optional[str] = None
    detail: Optional[str] = None
    affected_columns: Optional[list[str]] = None


class RecordValue(CamelModel):
    """A single extracted value for a column."""

    column_name: str
    value: str  # empty string if it could not be identified


class ExtractionResult(CamelModel):
    """Response for a successful extraction process."""

    extraction_id: UUID
    record: list[RecordValue]
    # First data record lands on row 2 (row 1 is the single header row — ADR-0013).
    row_number: int = Field(ge=2)
