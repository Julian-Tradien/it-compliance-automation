# 🛡️ AI-Audit: IT-Compliance Automation Framework
**Automatisierte Gap-Analyse technischer Infrastrukturen gegen regulatorische Vorgaben.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Ollama Support](https://img.shields.io/badge/Ollama-Local%20LLM-orange.svg)](https://ollama.ai/)
[![Security: Local-First](https://img.shields.io/badge/Security-Data%20Privacy%20First-green.svg)](#)

## Business Case & Mehrwert
In der IT-Prüfung und Beratung (IT-Audit) stellt der Abgleich von Soll-Vorgaben (z.B. MaRisk, BAIT, ISO 27001) mit technischen Ist-Konfigurationen einen massiven Flaschenhals dar. 

**AI-Audit** transformiert diesen Prozess:
* **Zeitersparnis:** Reduktion des manuellen Review-Aufwands um bis zu 80%.
* **Präzision:** Vermeidung von menschlichen Übertragungsfehlern durch KI-gestütztes Logical-Mapping.
* **Datenschutz:** Vollständiger On-Premise-Betrieb möglich – sensible Konfigurationsdaten (JSON-Snapshots) verlassen niemals die kontrollierte Umgebung.

---

## Interface

![Datenbankansicht](docs/Datenbankansicht.png)

---

## Technische Architektur
Das System ist modular aufgebaut, um eine einfache Erweiterung auf neue Richtlinienformate oder Datenquellen (z.B. Cloud-API-Exports) zu ermöglichen:

1.  **Extraction Layer:** Nutzt `PyMuPDF` für hochpräzises PDF-Parsing und Bereinigung von Dokumenten-Artefakten.
2.  **Reasoning Engine:** Ein lokales `Gemma2:9b` Modell via LangChain/Ollama evaluiert technische Parameter gegen semantische Richtlinientexte.
3.  **Persistence Layer:** SQLite3-Datenbank zur Speicherung von Befunden, Empfehlungen und Metadaten.
4.  **Reporting:** Dynamische PDF-Generierung mit automatischer UTF-8/Latin-1-Kompensation.

---

## Quality Assurance & Testing
Das Framework nutzt `pytest` für automatisierte Unit- und Integrationstests.

---
## 📂 Projektstruktur

```text
it-compliance-automation/
├── data/
│   ├── policies/     # PDF-Richtlinien (z.B. ISO 27001)
│   |── snapshots/    # System-Konfigurationen als JSON
|   └── output        # Beispielberichte
├── src/
│   ├── analyzer.py   # KI-Logik: Kontext-Audit & Prompt-Orchestrierung
│   ├── parser.py     # Dokumenten-Extraktion & Text-Normalisierung
│   ├── reporter.py   # PDF-Engine für Compliance-Berichte
│   ├── database.py   # Datenbank-Layer (CRUD)
│   └── config.py     # Zentrales Logging & System-Setup
├── app.py            # Streamlit Dashboard (Hauptanwendung)
└── requirements.txt  # Projekt-Abhängigkeiten
```

# Setup & Deployment Guide
Voraussetzungen
- Ollama installiert.

- Modell lokal geladen: ``ollama pull gemma2:9b``

# Installation

1. Repository klonen & Umgebung einrichten:
```Bash
git clone https://github.com/Julian-Tradien/it-compliance-automation.git
cd it-compliance-automation
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```
2. Dependencies installieren:
```Bash
pip install -r requirements.txt
```
3. Anwendung starten:
```Bash
streamlit run app.py
```

## ⚖️ Lizenz

Dieses Projekt ist unter der **MIT-Lizenz** lizenziert. Weitere Details finden Sie in der Datei [LICENSE](LICENSE).