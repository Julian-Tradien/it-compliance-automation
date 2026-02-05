# AI-Powered IT Compliance & Audit Checker

##  Projekt-Hintergrund
In der IT-Beratung ist der Abgleich von regulatorischen Anforderungen (z. B. ISO 27001, MaRisk) mit der tatsächlichen Systemlandschaft oft ein zeitintensiver, manueller Prozess. 

Dieses Tool demonstriert, wie **Large Language Models (LLMs)** genutzt werden können, um:
1.  Strukturierte Anforderungen aus unstrukturierten Richtlinien (PDF) zu extrahieren.
2.  Diese Anforderungen automatisiert gegen technische System-Konfigurationen (JSON-Snapshots) zu prüfen.
3.  Einen revisionssicheren Gap-Report zu erstellen.

## 🛠 Tech Stack
* **Sprache:** Python 3.x
* **KI-Framework:** LangChain (OpenAI GPT-4o Integration)
* **Frontend:** Streamlit (Web-UI für Auditoren)
* **Datenformate:** PDF (Soll-Zustand), JSON/YAML (Ist-Zustand)

##  Kernfunktionen
* **Automated Extraction:** Liest PDF-Richtlinien und identifiziert Kontrollpunkte.
* **Smart Matching:** Vergleicht technische Parameter (z.B. Passwortlängen, MFA-Status) mit den Richtlinien.
* **Risk Assessment:** Markiert Abweichungen und bewertet das Risiko (Critical, Warning, Compliant).

## 📂 Struktur
- `data/`: Beispiel-Policies und System-Snapshots.
- `src/`: Core-Logik für Parsing und KI-Analyse.
- `app.py`: Interaktives Dashboard zur Durchführung der Audits.