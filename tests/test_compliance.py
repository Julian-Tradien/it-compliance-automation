import pytest
import json
from src.analyzer import ComplianceAnalyzer
from src.parser import extract_text_from_pdf
from src.reporter import _clean_text
from unittest.mock import MagicMock, patch 
from src.analyzer import ComplianceAnalyzer

@pytest.fixture
def analyzer():
    return ComplianceAnalyzer()

# --- PARSER TESTS ---

def test_parser_file_not_found():
    """Testet, ob der Parser bei fehlender Datei einen leeren String liefert statt abzustürzen."""
    content = extract_text_from_pdf("data/non_existent_file.pdf")
    assert content == ""

def test_parser_corrupt_data(tmp_path):
    """Testet das Verhalten bei einer Datei, die kein PDF ist."""
    p = tmp_path / "fake.pdf"
    p.write_text("Das ist kein PDF Inhalt")
    content = extract_text_from_pdf(str(p))
    assert content == ""

# --- ANALYZER & KI TESTS ---

def test_analyzer_malformed_llm_json(analyzer):
    """Testet, ob der Analyzer bei kaputtem JSON-Output der KI die Error-Struktur zurückgibt."""
    
    # Wir erstellen ein Mock für die Antwort
    mock_response = MagicMock()
    # Simuliere kaputtes JSON (fehlende schließende Klammer)
    mock_response.content = "KI sagt: [{'control': 'Test', 'status': 'ERROR'" 
    
    # Wir patchen 'invoke' direkt in der Klasse ChatOllama
    # Das umgeht die Pydantic-Validierung der Instanz
    with patch("langchain_ollama.ChatOllama.invoke", return_value=mock_response):
        results = analyzer.analyze("Richtlinie", {"config": "test"})
        
        # Prüfung
        assert isinstance(results, list)
        assert results[0]["status"] == "ERROR"
        assert "Analyse-Ergebnis unlesbar" in results[0]["finding"]

def test_analyzer_json_extraction_logic(analyzer):
    """Prüft, ob die Regex-Extraktion JSON aus Fließtext filtern kann."""
    raw_text = "Natürlich! Hier ist das Ergebnis: [{'control': 'Test', 'status': 'COMPLIANT'}] Hoffe das hilft!"
    # Wir testen die interne Methode _extract_json_array
    cleaned = analyzer._extract_json_array(raw_text)
    assert cleaned.startswith("[")
    assert cleaned.endswith("]")

# --- REPORTER TESTS ---

def test_reporter_encoding_cleanup():
    """Testet, ob inkompatible Zeichen (Euro, spezielle Anführungszeichen) bereinigt werden."""
    dirty_text = "Kosten: 500€ für „Smart-Audit“ – Test…"
    clean_text = _clean_text(dirty_text)
    
    assert "Euro" in clean_text
    assert "..." in clean_text
    # Sicherstellen, dass es latin-1 kodierbar ist
    try:
        clean_text.encode('latin-1')
    except UnicodeEncodeError:
        pytest.fail("Text enthält immer noch nicht-latin-1 Zeichen!")

# --- DATABASE / DATA INTEGRITY ---

def test_snapshot_schema_validity():
    """Stellt sicher, dass unsere Beispiel-Snapshots die nötigen Felder für die KI haben."""
    with open("data/snapshots/system_audit_01.json", "r") as f:
        config = json.load(f)
        assert "system_name" in config, "Snapshot braucht einen Systemnamen für den Report."
        assert isinstance(config, dict)

# --- APP LOGIC / INTEGRATION ---

def test_analyzer_empty_input(analyzer):
    """Testet das Verhalten bei leeren Eingabedaten."""
    # Falls die Richtlinie leer ist, sollte die KI/der Code nicht crashen
    results = analyzer.analyze("", {})
    assert isinstance(results, list)