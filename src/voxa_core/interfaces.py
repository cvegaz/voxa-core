"""Extension seams that each product implements on top of the voxa-core engine.

The engine transcribes audio, enriches context, calls the LLM, parses responses,
and exports Excel — all domain-agnostic. The one place the domain leaks in is the
*extraction prompt*: how the transcribed narration plus the column schema is turned
into the instruction sent to the model. Each product supplies its own prompt
builder:

- Voxa (the base product): a generic flat-row prompt that asks the model to fill
  one JSON object keyed by the schema columns.
- playpro_stats: a football-specific prompt carrying game-state and roster context.

This module defines the ``PromptBuilder`` protocol that seam must satisfy. It is a
structural (``typing.Protocol``) contract, so a product's builder does not need to
inherit from anything — it just needs a matching ``build`` method.

Contract scope (deliberate): the protocol declares only the *minimum* every builder
must accept — enriched context, schema, transcribed text. A builder MAY accept
extra optional parameters; Voxa's own builder, for instance, also takes
``language`` and ``today`` for localized prompts and current-date injection. Those
are not promoted into this protocol yet because only one product uses them — the
rule is to generalize on a second real need (Voxa ADR-0018). When playpro_stats
grows English prompts, reconcile ``language``/``today`` into this contract then.
"""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from voxa_core.models import ColumnSchema


class PromptBuilder(Protocol):
    """Seam for turning a transcription + schema into the LLM extraction prompt."""

    def build(
        self,
        enriched_context: str,
        schema: "ColumnSchema",
        transcribed_text: str,
    ) -> str:
        """Build the extraction prompt for the given enriched context, schema, and text."""
        ...
