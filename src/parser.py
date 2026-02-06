import logging
from pathlib import Path
import fitz  # PyMuPDF

logger = logging.getLogger(__name__)

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extrahiert Text aus einer PDF-Datei mit PyMuPDF.
    Gibt bei Fehlern einen leeren String zurück und loggt das Problem.
    """
    path = Path(pdf_path)
    if not path.exists():
        logger.error(f"Datei nicht gefunden: {pdf_path}")
        return ""

    text = ""
    try:
        # 'with' context manager für automatisches Schließen der Datei
        with fitz.open(str(path)) as doc:
            for page in doc:
                text += page.get_text("text") + "\n"
        
        # Säuberung: Entfernt unnötige Null-Bytes, die oft in PDFs vorkommen
        return text.replace('\0', '').strip()

    except Exception as e:
        logger.exception(f"Kritischer Fehler beim PDF-Parsing von {pdf_path}")
        return ""

if __name__ == "__main__":
    # Testlauf mit zentralem Logging (falls vorhanden)
    logging.basicConfig(level=logging.INFO)
    
    sample_pdf = "data/policies/IT-Sicherheitsrichtlinie_V1.pdf"
    content = extract_text_from_pdf(sample_pdf)
    
    if content:
        print(f"Erfolgreich extrahiert: {len(content)} Zeichen.")
        print("-" * 30 + "\n" + content[:500] + "...")
    else:
        print("Extraktion fehlgeschlagen.")