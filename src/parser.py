import PyPDF2

def extract_text_from_pdf(pdf_path):
    """Extrahiert den gesamten Text aus einer PDF-Datei."""
    text = ""
    try:
        with open(pdf_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Fehler beim Lesen der PDF: {str(e)}"

if __name__ == "__main__":
    # Kleiner Testlauf
    sample_pdf = "data/policies/IT-Sicherheitsrichtlinie_V1.pdf"
    content = extract_text_from_pdf(sample_pdf)
    print("Extrahierter Inhalt der Richtlinie:")
    print("-" * 30)
    print(content)