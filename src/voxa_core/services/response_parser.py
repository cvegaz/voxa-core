"""ResponseParser service for parsing and validating the LLM's JSON responses."""

import json
import re

from voxa_core.models import ColumnSchema
from voxa_core.date_normalizer import is_date_type, normalize_date_value
from voxa_core.exceptions import LLMInvalidResponseError


class ResponseParser:
    """Parses and validates the model's JSON responses against a ColumnSchema."""

    def parse(
        self,
        raw_response: str,
        schema: ColumnSchema,
        language: str = "es",
        fill_missing: bool = True,
    ) -> dict[str, str]:
        """
        Parse the model's response as JSON.
        Validate that the keys correspond to the columns in the schema (keys not in
        the schema are always dropped).
        Normalize values of date-typed columns to the session language's date form.
        Return a dict {column_name: value}.

        Args:
            raw_response: Raw JSON string response from the model.
            schema: ColumnSchema defining expected columns.
            language: Session language ("es"/"en") for date formatting.
            fill_missing: When ``True`` (default), missing or null columns are
                included with an empty string — a dense record where every schema
                column is present (Voxa's flat-row semantics). When ``False``, they
                are omitted entirely — a sparse record carrying only the fields the
                model actually returned (playpro_stats' semantics: an unmentioned
                field did not happen and is not stored — see pps ADR-0004).

        Returns:
            Dictionary mapping column names to string values.

        Raises:
            LLMInvalidResponseError: If raw_response is not valid JSON.
        """
        parsed = self._loads_lenient(raw_response)

        if not isinstance(parsed, dict):
            raise LLMInvalidResponseError(
                detail="La respuesta del LLM no es un objeto JSON válido."
            )

        result: dict[str, str] = {}
        for column in schema.columns:
            value = parsed.get(column.name)
            if value is None:
                # Missing or explicit null: fill with "" (dense) or omit (sparse).
                if fill_missing:
                    result[column.name] = ""
                continue
            text = str(value)
            if is_date_type(column.data_type):
                text = normalize_date_value(text, language)
            result[column.name] = text

        return result

    def _loads_lenient(self, raw_response: str) -> object:
        """Parse JSON tolerantly: models often wrap the object in a ```json fence or
        surround it with prose. Try the raw string, then a fence-stripped version,
        then the first ``{`` … last ``}`` slice. Raise if none parse.
        """
        candidates = [raw_response]
        if isinstance(raw_response, str):
            text = raw_response.strip()
            if text.startswith("```"):
                unfenced = re.sub(r"^```[a-zA-Z0-9]*\n?", "", text)
                unfenced = re.sub(r"\n?```\s*$", "", unfenced).strip()
                candidates.append(unfenced)
            start, end = text.find("{"), text.rfind("}")
            if start != -1 and end > start:
                candidates.append(text[start : end + 1])

        for candidate in candidates:
            try:
                return json.loads(candidate)
            except (json.JSONDecodeError, TypeError):
                continue

        preview = raw_response[:200] if isinstance(raw_response, str) else raw_response
        raise LLMInvalidResponseError(
            detail=f"La respuesta del LLM no es JSON válido: {preview!r}"
        )
