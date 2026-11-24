"""
Unit tests for SafetyService and clinical red-flag triage detection.
"""
from backend.app.services.safety_service import SafetyService

def test_screen_text_cardiac_red_flag(safety_service: SafetyService):
    res = safety_service.screen_text("I have severe chest pain and pressure radiating to my arm")
    assert res.has_red_flag is True
    assert res.requires_immediate_attention is True
    assert any("chest pain" in flag or "chest pressure" in flag for flag in res.red_flags_found)
    assert res.safety_message is not None

def test_screen_text_respiratory_red_flag(safety_service: SafetyService):
    res = safety_service.screen_text("Patient cannot breathe and is choking")
    assert res.has_red_flag is True
    assert res.requires_immediate_attention is True

def test_screen_text_benign_symptom(safety_service: SafetyService):
    res = safety_service.screen_text("Mild throat tickle after drinking cold water")
    assert res.has_red_flag is False
    assert res.requires_immediate_attention is False
    assert res.safety_message is None

def test_screen_symptoms_list(safety_service: SafetyService):
    res = safety_service.screen_symptoms(["dry cough", "fatigue", "coughing blood"])
    assert res.has_red_flag is True
    assert "coughing blood" in res.red_flags_found

def test_screen_syndromes_dengue_cluster(safety_service: SafetyService):
    alert = safety_service.screen_syndromes(
        symptoms=["high fever", "body pain", "red spots"],
        raw_text="I have high fever, body pain, red spots on the back",
    )
    assert alert is not None
    assert "Dengue" in alert.conditionName
    assert "Papaya Leaf" in alert.supportiveHerbs or "Giloy" in alert.supportiveHerbs
    assert any("platelet" in a.lower() or "cbc" in a.lower() for a in alert.recommendedActions)

def test_screen_syndromes_dengue_dizziness_typo(safety_service: SafetyService):
    alert = safety_service.screen_syndromes(
        symptoms=["high fever", "body pain", "diziness"],
        raw_text="high fever, body pain, diziness",
    )
    assert alert is not None
    assert "Dengue" in alert.conditionName

def test_screen_syndromes_malaria_cluster(safety_service: SafetyService):
    alert = safety_service.screen_syndromes(
        symptoms=["fever", "chills", "sweating"],
        raw_text="I am experiencing periodic fever with chills and sweating",
    )
    assert alert is not None
    assert "Malaria" in alert.conditionName

def test_screen_syndromes_benign_no_false_positive(safety_service: SafetyService):
    alert = safety_service.screen_syndromes(
        symptoms=["dry cough", "throat irritation"],
        raw_text="I have a dry cough and mild throat irritation",
    )
    assert alert is None
