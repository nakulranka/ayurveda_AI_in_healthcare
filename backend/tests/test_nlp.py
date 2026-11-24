"""
Unit tests for NLPService symptom extraction, negation detection, and normalization.
"""
import pytest
from backend.app.services.nlp_service import NLPService

def test_extract_symptoms_basic(nlp_service: NLPService):
    text = "I have a dry cough and throat irritation"
    extracted = nlp_service.extract_symptoms(text)
    assert len(extracted) >= 2
    terms = [e.text for e in extracted]
    assert "dry cough" in terms
    assert "throat irritation" in terms
    assert all(not e.negated for e in extracted)

def test_extract_symptoms_with_negation(nlp_service: NLPService):
    text = "Patient denies fever, but complains of severe headache and mild joint pain"
    extracted = nlp_service.extract_symptoms(text)
    fever = next((e for e in extracted if e.text == "fever"), None)
    headache = next((e for e in extracted if "headache" in e.text), None)

    assert fever is not None
    assert fever.negated is True

    assert headache is not None
    assert headache.negated is False
    assert headache.severity == "severe"

def test_extract_symptoms_empty_string(nlp_service: NLPService):
    extracted = nlp_service.extract_symptoms("")
    assert extracted == []

def test_extract_symptoms_unrecognized_text(nlp_service: NLPService):
    extracted = nlp_service.extract_symptoms("The weather is pleasant and sunny today")
    assert extracted == []

@pytest.mark.asyncio
async def test_async_extract_adapter(nlp_service: NLPService):
    normalized = await nlp_service.extract("I am suffering from acid reflux and heartburn")
    assert len(normalized) >= 1
    labels = [n.label for n in normalized]
    assert any("reflux" in l or "heartburn" in l for l in labels)
