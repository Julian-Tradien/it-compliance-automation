import logging
from datetime import datetime
from fpdf import FPDF

logger = logging.getLogger(__name__)

class CompliancePDF(FPDF):
    def header(self):
        self.set_font("helvetica", "B", 16)
        self.cell(0, 10, "IT-Compliance Audit Bericht", ln=True, align="C")
        self.set_font("helvetica", "I", 10)
        timestamp = datetime.now().strftime('%d.%m.%Y %H:%M')
        self.cell(0, 10, f"Generiert am: {timestamp}", ln=True, align="R")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.cell(0, 10, f"Seite {self.page_no()}/{{nb}}", align="C")

def _clean_text(text: str) -> str:
    """Ersetzt inkompatible Zeichen für den Standard-FPDF Latin-1 Output."""
    if not text:
        return ""
    # Bekannte Problemzeichen ersetzen
    replacements = {
        "€": "Euro",
        "„": '"', "“": '"', "”": '"', "–": "-",
        "—": "-", "…": "..."
    }
    for char, rep in replacements.items():
        text = text.replace(char, rep)
    # Alles, was nicht in latin-1 kodierbar ist, entfernen/ersetzen
    return text.encode('latin-1', 'replace').decode('latin-1')

def create_pdf(audit_info: tuple, findings: list) -> bytes:
    """
    audit_info: (id, timestamp, policy_name, system_name)
    findings: List[Tuple(control, status, finding, recommendation)]
    """
    try:
        pdf = CompliancePDF()
        pdf.alias_nb_pages()
        pdf.add_page()
        
        # Meta-Daten Block
        pdf.set_font("helvetica", "B", 12)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(0, 10, "Audit Details", ln=True, fill=True)
        
        pdf.set_font("helvetica", "", 10)
        details = [
            f"System: {audit_info[3]}",
            f"Richtlinie: {audit_info[2]}",
            f"Zeitpunkt: {audit_info[1]}"
        ]
        for line in details:
            pdf.cell(0, 8, _clean_text(line), ln=True)
        pdf.ln(10)

        # Ergebnisse
        pdf.set_font("helvetica", "B", 14)
        pdf.cell(0, 10, "Audit-Ergebnisse im Detail", ln=True)
        pdf.ln(5)

        for ctrl, status, find, rec in findings:
            # Status-Farbe setzen
            color = (0, 128, 0) if status == "COMPLIANT" else (200, 0, 0)
            pdf.set_text_color(*color)
            
            pdf.set_font("helvetica", "B", 11)
            pdf.multi_cell(0, 8, _clean_text(f"[{status}] {ctrl}"))
            
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("helvetica", "", 10)
            pdf.multi_cell(0, 6, _clean_text(f"Befund: {find}"))
            
            pdf.set_font("helvetica", "I", 10)
            pdf.multi_cell(0, 6, _clean_text(f"Empfehlung: {rec}"))
            pdf.ln(5)

        logger.info(f"PDF erfolgreich generiert für Audit ID: {audit_info[0]}")
        # 'S' liefert String-Buffer, den wir für Streamlit in bytes wandeln
        return pdf.output(dest='S').encode('latin-1')

    except Exception as e:
        logger.exception("Fehler bei der PDF-Erstellung")
        return b""