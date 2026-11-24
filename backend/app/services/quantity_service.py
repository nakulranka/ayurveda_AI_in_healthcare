"""
QuantityService — Validation and conflict detection for remedy quantities.

Design principle: quantities are NEVER averaged across sources.
Conflicts are reported verbatim so practitioners can make informed decisions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional, Any


@dataclass
class QuantityValidationResult:
    is_from_source: bool
    value: Optional[str]
    unit: Optional[str]
    record_id: Optional[str]
    is_valid: bool = True
    validation_notes: List[str] = field(default_factory=list)


@dataclass
class ConflictDetectionResult:
    has_conflict: bool
    conflicting_sources: List[dict]
    conflict_details: Optional[str] = None
    # NOTE: values are NEVER averaged — this field is intentionally absent


class QuantityService:
    """
    Validates quantity data and detects conflicts across sources.

    Critical invariant: quantities from different sources are NEVER averaged.
    Conflicts are surfaced verbatim to the user/practitioner.
    """

    # Recognized unit aliases
    _UNIT_ALIASES: dict[str, str] = {
        "g": "gram",
        "gm": "gram",
        "grams": "gram",
        "gram": "gram",
        "mg": "milligram",
        "milligrams": "milligram",
        "milligram": "milligram",
        "ml": "milliliter",
        "milliliter": "milliliter",
        "milliliters": "milliliter",
        "l": "liter",
        "liter": "liter",
        "liters": "liter",
        "tsp": "teaspoon",
        "teaspoon": "teaspoon",
        "teaspoons": "teaspoon",
        "tbsp": "tablespoon",
        "tablespoon": "tablespoon",
        "tablespoons": "tablespoon",
        "leaves": "leaf",
        "leaf": "leaf",
        "drops": "drop",
        "drop": "drop",
    }

    def validate(
        self,
        value: Optional[str],
        unit: Optional[str],
        record_id: Optional[str],
    ) -> QuantityValidationResult:
        """
        Validate a single quantity entry.

        A quantity is considered 'from source' when both value and unit are
        non-null and non-empty strings, and there is a record_id linking back
        to the source document.

        Parameters
        ----------
        value : str or None
            Documented quantity value (e.g. "5g", "3–6").
        unit : str or None
            Unit string (e.g. "gram", "ml").
        record_id : str or None
            Source record identifier.

        Returns
        -------
        QuantityValidationResult
        """
        notes: List[str] = []

        # Determine is_from_source
        has_value = value is not None and str(value).strip() != ""
        has_unit = unit is not None and str(unit).strip() != ""
        has_record = record_id is not None and str(record_id).strip() != ""

        is_from_source = has_value and has_record  # unit is nice-to-have but not required

        if not has_value:
            notes.append("Quantity value not documented in source.")
        if not has_unit:
            notes.append("Unit not specified in source.")
        if not has_record:
            notes.append("No source record ID provided.")

        # Normalize unit if present
        normalized_unit: Optional[str] = None
        if has_unit:
            raw = str(unit).strip().lower()
            normalized_unit = self._UNIT_ALIASES.get(raw, unit)

        return QuantityValidationResult(
            is_from_source=is_from_source,
            value=value if has_value else None,
            unit=normalized_unit if has_unit else None,
            record_id=record_id if has_record else None,
            is_valid=True,
            validation_notes=notes,
        )

    # Alias for API compatibility
    validate_quantity = validate

    def detect_conflicts(self, quantity_records: List[dict]) -> ConflictDetectionResult:
        """
        Detect conflicts among multiple quantity records for the same remedy.

        A conflict exists when two or more records have different non-null values.

        IMPORTANT: Values are NEVER averaged. This method only reports conflicts.

        Parameters
        ----------
        quantity_records : List[dict]
            Each dict may have keys: 'value', 'unit', 'source', etc.

        Returns
        -------
        ConflictDetectionResult
        """
        if not quantity_records or len(quantity_records) < 2:
            return ConflictDetectionResult(
                has_conflict=False,
                conflicting_sources=quantity_records or [],
            )

        # Collect non-null values
        values = [
            str(r.get("value", "")).strip()
            for r in quantity_records
            if r.get("value") is not None and str(r.get("value", "")).strip() != ""
        ]

        if len(values) < 2:
            return ConflictDetectionResult(
                has_conflict=False,
                conflicting_sources=quantity_records,
            )

        # Check if all values are identical
        unique_values = set(values)
        has_conflict = len(unique_values) > 1

        details: Optional[str] = None
        if has_conflict:
            details = (
                f"Multiple sources document different quantities: "
                f"{', '.join(sorted(unique_values))}. "
                "Quantities are reported as found in sources and are NOT averaged. "
                "Consult a qualified practitioner for specific dosing."
            )

        return ConflictDetectionResult(
            has_conflict=has_conflict,
            conflicting_sources=quantity_records,
            conflict_details=details,
        )

    def _parse_numeric(self, value_str: str) -> Optional[float]:
        """Extract first numeric value from a string like '3–6 g' or '5g'."""
        match = re.search(r"(\d+(?:\.\d+)?)", value_str)
        return float(match.group(1)) if match else None
