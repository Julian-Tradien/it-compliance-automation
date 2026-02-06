import json
import logging
import re
from typing import List, Dict, Any
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

logger = logging.getLogger(__name__)

class ComplianceAnalyzer:
    def __init__(self, model_name: str = "gemma2:9b"):
        self.llm = ChatOllama(model=model_name, temperature=0)

    def _extract_json_array(self, text: str) -> str:
        #Extrahiert JSON-Array aus dem KI-Output, um Text-Rauschen zu entfernen.
        pattern = r'\[\s*\{.*\}\s*\]'
        match = re.search(pattern, text, re.DOTALL)
        return match.group(0) if match else text

    def analyze(self, policy_text: str, system_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        # Verhindert Konflikte zwischen JSON-Klammern und f-Strings
        config_str = json.dumps(system_config, indent=2).replace("{", "{{").replace("}", "}}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Du bist ein IT-Compliance-Auditor. 
            Prüfe den Ist-Zustand (JSON) gegen den Soll-Zustand (Richtlinie).
            Antworte NUR mit einer validen JSON-Liste im folgenden Format:
            [
                {{
                    "control": "Kapitelname",
                    "status": "COMPLIANT" oder "NON_COMPLIANT",
                    "finding": "Beschreibung",
                    "recommendation": "Handlungsempfehlung"
                }}
            ]"""),
            ("user", f"RICHTLINIE:\n{{policy}}\n\nIST-ZUSTAND (JSON):\n{config_str}")
        ])

        try:
            logger.info("KI-Analyse-Chain wird gestartet...")
            chain = prompt | self.llm
            response = chain.invoke({"policy": policy_text})
            
            raw_content = response.content
            json_str = self._extract_json_array(raw_content)
            
            return json.loads(json_str)

        except json.JSONDecodeError as e:
            logger.error(f"Ungültiges JSON-Format von KI geliefert. Rohdaten: {raw_content[:100]}...")
            return [{"control": "System-Fehler", "status": "ERROR", "finding": "Analyse-Ergebnis unlesbar.", "recommendation": "Wiederholen."}]
        except Exception as e:
            logger.exception("Kritischer Fehler während der Compliance-Analyse.")
            raise

if __name__ == "__main__":
    from parser import extract_text_from_pdf
    from src.config import setup_logging
    setup_logging()

    policy = extract_text_from_pdf("data/policies/IT-Sicherheitsrichtlinie_V1.pdf")
    with open("data/snapshots/system_audit_01.json", "r") as f:
        config = json.load(f)

    analyzer = ComplianceAnalyzer()
    print("Starte lokale KI-Analyse via Ollama (Llama 3)...")
    result = analyzer.analyze(policy, config)
    print("\n--- LOKALER AUDIT REPORT ---")
    print(result)