"""
Unit tests for QuantityService validation, normalization, and conflict detection.
"""
from backend.app.services.quantity_service import QuantityService

def test_validate_quantity_present(quantity_service: QuantityService):
    res = quantity_service.validate_quantity(value="3-6", unit="gram", record_id="AYUR-001")
    assert res.is_valid is True
    assert res.is_from_source is True
    assert res.value == "3-6"
    assert res.unit == "gram"

def test_validate_quantity_missing(quantity_service: QuantityService):
    res = quantity_service.validate_quantity(value=None, unit=None, record_id="AYUR-999")
    assert res.is_from_source is False
    assert res.value is None
    assert res.unit is None

def test_detect_conflicts_agreeing_quantities(quantity_service: QuantityService):
    sources = [
        {"source": "API Vol I", "value": "3", "unit": "gram"},
        {"source": "CCRAS Monograph", "value": "3", "unit": "gram"},
    ]
    res = quantity_service.detect_conflicts(sources)
    assert res.has_conflict is False

def test_detect_conflicts_disagreeing_quantities(quantity_service: QuantityService):
    sources = [
        {"source": "API Vol I", "value": "2", "unit": "gram"},
        {"source": "Traditional Compendium", "value": "10", "unit": "gram"},
    ]
    res = quantity_service.detect_conflicts(sources)
    assert res.has_conflict is True
    assert res.conflict_details is not None
    # Verify values are NEVER averaged
    assert not hasattr(res, "averaged_value")
