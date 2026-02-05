import json
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

class ComplianceAnalyzer:
    def __init__(self):
        # Wir nutzen das lokale llama3 Modell
        self.llm = ChatOllama(model="llama3", temperature=0)

    def analyze(self, policy_text, system_config):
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
            ("user", f"RICHTLINIE:\n{policy_text}\n\nIST-ZUSTAND (JSON):\n{json.dumps(system_config)}")
        ])

        chain = prompt | self.llm
        response = chain.invoke({}) # Die Daten sind schon im Prompt-String oben drin
        return response.content

if __name__ == "__main__":
    from parser import extract_text_from_pdf
    
    # Pfade anpassen falls nötig
    policy = extract_text_from_pdf("data/policies/IT-Sicherheitsrichtlinie_V1.pdf")
    with open("data/snapshots/system_audit_01.json", "r") as f:
        config = json.load(f)

    analyzer = ComplianceAnalyzer()
    print("Starte lokale KI-Analyse via Ollama (Llama 3)...")
    result = analyzer.analyze(policy, config)
    print("\n--- LOKALER AUDIT REPORT ---")
    print(result)